# Image Ollama có sẵn model bên trong: deploy không cần tải model nữa.
FROM ollama/ollama:latest

ARG EMBED_MODEL=bge-m3
ARG LLM_MODEL=qwen3:4b-instruct

# Bật server tạm trong lúc build để pull model, xong thì tắt.
RUN ollama serve > /tmp/serve.log 2>&1 & PID=$! && \
    for i in $(seq 1 30); do ollama list >/dev/null 2>&1 && break; sleep 1; done && \
    ollama pull "$EMBED_MODEL" && \
    ollama pull "$LLM_MODEL" && \
    ollama list && \
    kill $PID

ENV OLLAMA_HOST=0.0.0.0:11434 \
    OLLAMA_KEEP_ALIVE=30m
