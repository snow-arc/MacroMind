FROM python:3.12-slim

WORKDIR /srv/ai-service
COPY requirements-serve.txt .
RUN pip install --no-cache-dir -r requirements-serve.txt

COPY app ./app
COPY training ./training
ENV PYTHONPATH=/srv/ai-service/training \
    PYTHONUNBUFFERED=1 \
    MACROMIND_HOME=/data \
    MACROMIND_HOST=0.0.0.0 \
    MACROMIND_API_ONLY=1 \
    HF_HOME=/data/huggingface

VOLUME /data
EXPOSE 8800
HEALTHCHECK --interval=30s --timeout=5s --start-period=600s \
    CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8800/health')"
CMD ["python", "-m", "macromind_ai.cli.serve"]
