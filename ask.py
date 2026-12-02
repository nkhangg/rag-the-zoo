"""Bước 2 — Hỏi đáp: câu hỏi → embed (bge-m3) → top-k chunk → prompt → LLM → trả lời + nguồn.

Cách chạy:
    source venv/bin/activate
    export OLLAMA_HOST=http://<ollama-server>:11434   # hoặc khai báo trong .env
    python ask.py "Sao la sống ở đâu?"     # hỏi 1 câu
    python ask.py                           # hỏi liên tục (gõ 'q' để thoát)
    python ask.py -k 6 --show-context "…"  # lấy 6 chunk, in cả context đã tìm được

Trong Docker:
    docker compose run --rm app python ask.py "Giá vé Thảo Cầm Viên bao nhiêu?"
"""

import argparse
import os
import sys
import time
from pathlib import Path

import chromadb
from dotenv import load_dotenv
import ollama

load_dotenv(Path(__file__).parent / ".env")  # IP server để trong .env, không commit

DB_DIR = Path(os.environ.get("VECTORDB_DIR", Path(__file__).parent / "vectordb"))
COLLECTION = "zoo_vn"
EMBED_MODEL = os.environ.get("EMBED_MODEL", "bge-m3")
LLM_MODEL = os.environ.get("LLM_MODEL", "qwen3:4b-instruct")
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")

SYSTEM_PROMPT = """Bạn là trợ lý về sở thú, vườn quốc gia, khu bảo tồn và động vật quý hiếm ở Việt Nam.

Quy tắc:
1. CHỈ trả lời dựa trên phần TÀI LIỆU được cung cấp. Không dùng hiểu biết bên ngoài.
2. Không được bịa. CHỈ KHI tài liệu hoàn toàn không liên quan đến câu hỏi thì mới trả lời đúng một câu: "Mình không tìm thấy thông tin này trong tài liệu." Nếu đã trả lời được (dù chỉ một phần) thì KHÔNG thêm câu đó; thiếu phần nào thì nói ngắn gọn phần đó không có trong tài liệu.
3. Luôn trả lời bằng tiếng Việt, ngắn gọn, đúng trọng tâm.
4. Ghi số nguồn trong ngoặc vuông sau ý lấy từ tài liệu, ví dụ [1] hoặc [2][3].
5. Với giá vé, giờ mở cửa, tình trạng hoạt động: nêu ngày cập nhật của tài liệu và nhắc người dùng kiểm tra lại với đơn vị.
6. Nếu các tài liệu mâu thuẫn, nói rõ chỗ mâu thuẫn; ưu tiên tài liệu có ngày cập nhật mới hơn."""


def retrieve(col, client, question: str, k: int):
    """Embed câu hỏi bằng CÙNG model lúc ingest, lấy k chunk giống nhất."""
    qvec = client.embed(model=EMBED_MODEL, input=question)["embeddings"]
    res = col.query(query_embeddings=qvec, n_results=k,
                    include=["documents", "metadatas", "distances"])
    return [
        {"text": d, "meta": m, "score": 1 - dist}  # cosine distance → similarity
        for d, m, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0])
    ]


def build_prompt(question: str, hits) -> str:
    blocks = []
    for i, h in enumerate(hits, 1):
        m = h["meta"]
        info = f"[{i}] {m['title']}" + (f" — {m['section']}" if m.get("section") else "")
        if m.get("retrieved"):
            info += f" (cập nhật {m['retrieved']})"
        blocks.append(f"{info}\n{h['text']}")
    context = "\n\n---\n\n".join(blocks)
    return f"TÀI LIỆU:\n\n{context}\n\n===\n\nCÂU HỎI: {question}"


def print_sources(hits):
    print("\nNguồn:")
    for i, h in enumerate(hits, 1):
        m = h["meta"]
        sec = f" — {m['section']}" if m.get("section") else ""
        src = m.get("source", "").split(" ; ")[0]
        print(f"  [{i}] {m['title']}{sec}  (giống {h['score']:.2f}, data/{m['file']})")
        if src:
            print(f"      {src}")


def answer(col, client, question: str, k: int, show_context: bool):
    t0 = time.time()
    hits = retrieve(col, client, question, k)
    t_search = time.time() - t0

    if show_context:
        print("\n===== CONTEXT =====")
        for i, h in enumerate(hits, 1):
            print(f"\n[{i}] ({h['score']:.2f}) {h['text'][:500]}")
        print("\n===================\n")

    stream = client.chat(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_prompt(question, hits)},
        ],
        stream=True,
        options={"temperature": 0.2, "num_ctx": 8192},
    )
    print()
    t1, first = time.time(), None
    for part in stream:
        if first is None:
            first = time.time() - t1
        print(part["message"]["content"], end="", flush=True)
    print()
    print_sources(hits)
    print(f"\n(tìm {t_search:.1f}s · chờ token đầu {first or 0:.1f}s · tổng {time.time() - t0:.1f}s)")


def main():
    ap = argparse.ArgumentParser(description="Hỏi đáp RAG trên dữ liệu sở thú & bảo tồn VN")
    ap.add_argument("question", nargs="*", help="câu hỏi (bỏ trống để hỏi liên tục)")
    ap.add_argument("-k", type=int, default=4, help="số chunk lấy làm context (mặc định 4)")
    ap.add_argument("--show-context", action="store_true", help="in các chunk tìm được")
    ap.add_argument("--db", default=str(DB_DIR), help="thư mục ChromaDB (mặc định ./vectordb)")
    args = ap.parse_args()

    try:
        col = chromadb.PersistentClient(path=args.db).get_collection(COLLECTION)
    except Exception:
        sys.exit(f"Chưa có dữ liệu trong {args.db}. Chạy `python ingest.py` trước.")
    client = ollama.Client(host=OLLAMA_HOST, timeout=900)
    try:
        client.list()
    except Exception:
        sys.exit(f"Không kết nối được Ollama tại {OLLAMA_HOST}.\n"
                 f"Đặt đúng server, vd: export OLLAMA_HOST=http://<server>:11434")

    if args.question:
        answer(col, client, " ".join(args.question), args.k, args.show_context)
        return

    print(f"Hỏi gì cũng được về sở thú & bảo tồn VN ({col.count()} chunk). Gõ 'q' để thoát.")
    while True:
        try:
            q = input("\n❓ ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if q.lower() in {"q", "quit", "exit"}:
            break
        if q:
            answer(col, client, q, args.k, args.show_context)


if __name__ == "__main__":
    main()
