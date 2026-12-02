FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY *.py ./
COPY data/ ./data/

# vector DB nằm trong volume để giữ lại giữa các lần chạy
ENV VECTORDB_DIR=/app/vectordb
VOLUME ["/app/vectordb"]

CMD ["python", "ingest.py"]
