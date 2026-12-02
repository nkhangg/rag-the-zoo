"""Bước 1 — Indexing: đọc data/*.md → chunk → embed (bge-m3 trên server) → lưu ChromaDB.

Cách chạy:
    source venv/bin/activate
    export OLLAMA_HOST=http://<ollama-server>:11434   # hoặc khai báo trong .env
    python ingest.py --dry-run           # chỉ xem chunk, không embed
    python ingest.py --only "sao-la*"     # thử vài file
    python ingest.py                      # chạy toàn bộ (chạy lại sẽ bỏ qua chunk đã có)
    python ingest.py --reset              # xoá collection, ingest lại từ đầu
"""

import argparse
import hashlib
import os
import re
import sys
import time
from pathlib import Path

import chromadb
from dotenv import load_dotenv
import frontmatter
import ollama

load_dotenv(Path(__file__).parent / ".env")  # IP server để trong .env, không commit

DATA_DIR = Path(__file__).parent / "data"
DB_DIR = Path(os.environ.get("VECTORDB_DIR", Path(__file__).parent / "vectordb"))
COLLECTION = "zoo_vn"
EMBED_MODEL = os.environ.get("EMBED_MODEL", "bge-m3")
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")

CHUNK_WORDS = 400      # kích thước mỗi chunk (tính theo từ)
OVERLAP_WORDS = 60     # khoảng 15% chồng lấn giữa 2 chunk liền nhau
TABLE_ROWS = 25        # số dòng bảng mỗi chunk (luôn kèm dòng tiêu đề)
BATCH = 16             # số chunk gửi embed mỗi request

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)")


# ---------- Đọc & chia section ----------

def split_sections(body: str):
    """Chia markdown theo heading. Trả về list (đường dẫn heading, text)."""
    sections, path, buf = [], [], []

    def flush():
        text = "\n".join(buf).strip()
        if text:
            sections.append((" > ".join(path), text))
        buf.clear()

    for line in body.splitlines():
        m = HEADING_RE.match(line)
        if m:
            flush()
            level, title = len(m.group(1)), m.group(2).strip()
            path[:] = path[: level - 1] + [title]
        else:
            buf.append(line)
    flush()
    return sections


def split_blocks(text: str):
    """Tách section thành các khối: ('table', [dòng]) hoặc ('text', đoạn văn)."""
    blocks, table, para = [], [], []

    def end_para():
        if para:
            blocks.append(("text", "\n".join(para).strip()))
            para.clear()

    def end_table():
        if table:
            blocks.append(("table", table[:]))
            table.clear()

    for line in text.splitlines():
        if line.lstrip().startswith("|"):
            end_para()
            table.append(line)
        else:
            end_table()
            if line.strip():
                para.append(line)
            else:
                end_para()
    end_para()
    end_table()
    return [b for b in blocks if b[1]]


# ---------- Chunking ----------

def chunk_text(paragraphs):
    """Gom đoạn văn thành chunk khoảng CHUNK_WORDS từ, chồng lấn OVERLAP_WORDS."""
    words = []
    for p in paragraphs:
        words.extend(p.split())
        words.append("\n\n")  # giữ ranh giới đoạn
    chunks, start = [], 0
    while start < len(words):
        piece = words[start : start + CHUNK_WORDS]
        text = re.sub(r" ?\n\n ?", "\n\n", " ".join(piece)).strip()
        if text:
            chunks.append(text)
        if start + CHUNK_WORDS >= len(words):
            break
        start += CHUNK_WORDS - OVERLAP_WORDS
    return chunks


def chunk_table(rows):
    """Chia bảng theo nhóm dòng, mỗi chunk lặp lại dòng tiêu đề + dòng ---."""
    header, body = rows[:2], rows[2:]
    if len(rows) < 3 or not re.match(r"^\s*\|[\s:|-]+\|\s*$", rows[1]):
        header, body = [], rows
    return [
        "\n".join(header + body[i : i + TABLE_ROWS])
        for i in range(0, max(len(body), 1), TABLE_ROWS)
    ]


def chunk_file(path: Path):
    post = frontmatter.load(path)
    meta = post.metadata
    title = str(meta.get("title") or path.stem)
    source = meta.get("source") or meta.get("sources") or ""
    if isinstance(source, list):
        source = " ; ".join(map(str, source))

    base_meta = {
        "file": str(path.relative_to(DATA_DIR)),
        "title": title,
        "category": str(meta.get("category") or path.parent.name),
        "source": str(source),
        "retrieved": str(meta.get("retrieved") or ""),
    }

    chunks = []
    for section, text in split_sections(post.content):
        # bỏ heading cấp 1 trùng title cho gọn
        sec = section.split(" > ", 1)[1] if section.startswith(title + " > ") else (
            "" if section == title else section)
        paras, pieces = [], []
        for kind, content in split_blocks(text):
            if kind == "table":
                pieces += chunk_text(paras); paras = []
                pieces += chunk_table(content)
            else:
                paras.append(content)
        pieces += chunk_text(paras)

        for piece in pieces:
            header = f"{title}" + (f" — {sec}" if sec else "")
            chunks.append({
                # text đem đi embed có kèm tiêu đề để tìm chính xác hơn
                "document": f"{header}\n\n{piece}",
                "metadata": {**base_meta, "section": sec},
            })

    for i, c in enumerate(chunks):
        h = hashlib.sha1(c["document"].encode()).hexdigest()[:10]
        c["id"] = f"{base_meta['file']}#{i}:{h}"
        c["metadata"]["chunk"] = i
    return chunks


# ---------- Embed & lưu ----------

def embed(client: ollama.Client, texts, retries=3):
    for attempt in range(retries):
        try:
            return client.embed(model=EMBED_MODEL, input=texts)["embeddings"]
        except Exception as e:  # mạng chập chờn / server bận
            if attempt == retries - 1:
                raise
            print(f"\n  ! embed lỗi ({e}), thử lại sau 5s…")
            time.sleep(5)


def main():
    ap = argparse.ArgumentParser(description="Ingest data/ vào ChromaDB")
    ap.add_argument("--only", help="chỉ ingest file khớp glob, vd 'sao-la*' hoặc 'thuc-te/*'")
    ap.add_argument("--dry-run", action="store_true", help="chỉ chunk + thống kê, không embed")
    ap.add_argument("--reset", action="store_true", help="xoá collection trước khi ingest")
    ap.add_argument("--db", default=str(DB_DIR), help="thư mục ChromaDB (mặc định ./vectordb)")
    args = ap.parse_args()

    pattern = args.only or "*"
    if "/" not in pattern:
        pattern = f"*/{pattern}"
    if not pattern.endswith(".md"):
        pattern += "" if pattern.endswith("*") else "*"
    files = sorted(p for p in DATA_DIR.glob(pattern) if p.suffix == ".md" and p.name != "README.md")
    if not files:
        sys.exit(f"Không có file nào khớp {pattern}")

    all_chunks = []
    for f in files:
        all_chunks += chunk_file(f)

    words = [len(c["document"].split()) for c in all_chunks]
    print(f"{len(files)} file → {len(all_chunks)} chunk "
          f"(từ/chunk: min {min(words)}, tb {sum(words)//len(words)}, max {max(words)})")

    if args.dry_run:
        for c in all_chunks[:3]:
            print("\n---", c["id"], c["metadata"]["section"])
            print(c["document"][:400])
        return

    db = chromadb.PersistentClient(path=args.db)
    if args.reset:
        try:
            db.delete_collection(COLLECTION)
            print("Đã xoá collection cũ.")
        except Exception:
            pass
    col = db.get_or_create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})

    # bỏ qua chunk đã có (cho phép chạy lại khi bị ngắt)
    existing = set()
    ids = [c["id"] for c in all_chunks]
    for i in range(0, len(ids), 500):
        existing.update(col.get(ids=ids[i : i + 500], include=[])["ids"])
    todo = [c for c in all_chunks if c["id"] not in existing]
    print(f"Đã có {len(existing)}, cần embed {len(todo)}.")

    client = ollama.Client(host=OLLAMA_HOST, timeout=600)
    t0 = time.time()
    for i in range(0, len(todo), BATCH):
        batch = todo[i : i + BATCH]
        vecs = embed(client, [c["document"] for c in batch])
        col.add(
            ids=[c["id"] for c in batch],
            documents=[c["document"] for c in batch],
            metadatas=[c["metadata"] for c in batch],
            embeddings=vecs,
        )
        done = i + len(batch)
        el = time.time() - t0
        eta = el / done * (len(todo) - done)
        print(f"\r  {done}/{len(todo)}  {el:5.0f}s  còn ~{eta/60:4.1f} phút", end="", flush=True)
    print(f"\nXong. Collection '{COLLECTION}' có {col.count()} chunk → {args.db}")


if __name__ == "__main__":
    main()
