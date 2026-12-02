# RAG Learning — Quy trình

Stack: **Ollama** (LLM + embedding, free) · **ChromaDB** (vector DB) · **Python**

## Server model

Ollama chạy trên server riêng, máy local chỉ gọi API (không cần cài Ollama ở local).
Địa chỉ server ghi trong file `.env`, file này **không commit**:

```bash
cp .env.example .env
# sửa trong .env: OLLAMA_HOST=http://<ip-server>:11434
```

- Model: `bge-m3` (embedding, 1024 chiều) · `qwen3:4b-instruct` (LLM)
- Server chỉ có CPU 2 core, không GPU: embed khoảng 2s/lần, LLM khoảng 5 token/giây (khoảng 10–30s mỗi câu trả lời).
- Không dùng `qwen3:4b` thường: bản đó luôn "suy nghĩ", có thể sinh tới 2000 token, mất hơn 8 phút.

## Sơ đồ tổng quan

![Quy trình RAG](rag-flow.png)

> Ảnh vẽ từ `diagram.html`. Sửa HTML rồi chụp lại bằng Chrome headless nếu cần.

### Bản Mermaid

```mermaid
flowchart TD
    subgraph SETUP["0. Setup (làm 1 lần)"]
        S1[Cài Ollama] --> S2[ollama pull qwen3:4b-instruct<br/>ollama pull bge-m3]
        S2 --> S3[python3 -m venv venv<br/>pip install ollama chromadb]
    end

    subgraph INGEST["1. Nạp dữ liệu — Indexing (chạy khi data đổi)"]
        A[Tài liệu gốc<br/>PDF / DOCX / TXT / Web] --> B[Đọc & làm sạch text]
        B --> C[Chunking<br/>300–800 từ, overlap ~10–20%]
        C --> D[Embedding<br/>bge-m3 → vector]
        D --> E[(ChromaDB<br/>./vectordb)]
    end

    subgraph QUERY["2. Hỏi đáp — Retrieval + Generation"]
        Q[Câu hỏi user] --> QE[Embedding câu hỏi<br/>CÙNG model bge-m3]
        QE --> R[Tìm top-k chunk<br/>giống nhất]
        E -.-> R
        R --> P[Ghép prompt:<br/>context + câu hỏi]
        P --> L[LLM qwen3:4b-instruct]
        L --> ANS[Câu trả lời<br/>+ nguồn trích dẫn]
    end

    SETUP --> INGEST
    INGEST --> QUERY
```

## Bản ASCII (xem trong terminal)

```
 ┌──────────── 0. SETUP (1 lần) ─────────────┐
 │ Cài Ollama → pull qwen3:4b-instruct + bge-m3       │
 │ → venv → pip install ollama chromadb       │
 └─────────────────────┬──────────────────────┘
                       ▼
 ┌──────────── 1. INDEXING ──────────────────┐
 │ Tài liệu → Đọc/làm sạch → Chunk            │
 │        → Embed (bge-m3) → [ChromaDB]       │
 └─────────────────────┬──────────────────────┘
                       ▼ (vectordb)
 ┌──────────── 2. QUERY ─────────────────────┐
 │ Câu hỏi → Embed (bge-m3) → Top-k chunk     │
 │ → Prompt (context + câu hỏi)               │
 │ → LLM (qwen3:4b-instruct) → Trả lời + nguồn         │
 └────────────────────────────────────────────┘
```

## Deploy bằng Docker (máy khác)

Compose gồm 2 service: **`ollama`** (image có sẵn `bge-m3` + `qwen3:4b-instruct` bên trong) và **`app`** (ingest/ask).

```bash
git clone <repo> && cd rag-learning
cp .env.example .env
docker compose build                              # lần đầu tải ~3.7GB model vào image
docker compose up -d ollama
docker compose run --rm app python ingest.py      # nạp dữ liệu → ./vectordb
docker compose run --rm app python ask.py "Sao la sống ở đâu?"
docker compose run --rm app python ask.py         # hỏi liên tục
```

- Model nằm trong image, không có trong git. Máy deploy sẽ tự tải model lúc `docker compose build`.
- Muốn deploy mà máy đích không cần mạng: build xong thì `docker save rag-learning-ollama rag-learning-app | gzip > rag-images.tgz`, chép file sang rồi `docker load < rag-images.tgz`.
- Image build trên Mac (arm64) **không chạy được** trên server x86. Hãy build ngay trên máy đích, hoặc dùng `docker buildx build --platform linux/amd64`.
- Muốn app trong Docker gọi Ollama ở server khác: đặt `DOCKER_OLLAMA_HOST=http://<server>:11434` trong `.env`, rồi chạy `docker compose run --rm --no-deps app python ingest.py`.

**Chạy không cần Docker:**
```bash
python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt
cp .env.example .env   # sửa OLLAMA_HOST trong .env
python ingest.py
python ask.py "Giá vé Thảo Cầm Viên bao nhiêu?"   # thêm -k 6, --show-context nếu cần
```

> **Lỗi `Connection timed out` khi chạy trong container, dù máy host vẫn gọi được server:** thường là do một mạng Docker khác trên máy đang chiếm dải IP chứa IP server (vd server ở `172.18.x.x` mà máy có mạng Docker `172.18.0.0/16` thì gói tin sẽ bị mạng đó "nuốt"). Xem bằng
> `docker network ls -q | xargs docker network inspect --format '{{.Name}} {{range .IPAM.Config}}{{.Subnet}}{{end}}'`
> rồi xoá hoặc đổi subnet mạng đó, hoặc đặt `default-address-pools` trong cấu hình Docker daemon để tránh dải đó.

## Cấu trúc thư mục

```
rag-learning/
├── README.md
├── data/               # tài liệu gốc (188 file .md)
├── ingest.py           # bước 1: đọc → chunk → embed → lưu
├── ask.py              # bước 2: hỏi → tìm → LLM trả lời
├── requirements.txt
├── Dockerfile
├── docker-compose.yml  # ollama (kèm model) + app
├── ollama/Dockerfile   # image Ollama có sẵn model
├── .env.example        # copy thành .env
└── vectordb/           # Chroma tự tạo, không commit
```

## Ghi nhớ
- Embed lúc lưu và lúc hỏi **phải cùng model**. Đổi model thì phải ingest lại.
- Chunk quá to thì tìm kém chính xác, quá nhỏ thì mất ngữ cảnh.
- Prompt nên dặn LLM: *"Chỉ trả lời dựa trên context, không biết thì nói không biết"* để giảm bịa.
