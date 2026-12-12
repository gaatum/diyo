FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DEMO_MODE=1 \
    VOLUNTEER_CODE=demo \
    PORT=7860

# Tesseract is the offline fallback when no API key is set.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      tesseract-ocr tesseract-ocr-eng tesseract-ocr-nep tesseract-ocr-hin \
      tesseract-ocr-tam tesseract-ocr-tel \
 && rm -rf /var/lib/apt/lists/*

# Hugging Face Spaces runs containers as uid 1000; Render does not mind.
RUN useradd -m -u 1000 app
WORKDIR /home/app/wallfind

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app ./app
COPY seed ./seed
RUN mkdir -p data/uploads && chown -R app:app /home/app

USER app
EXPOSE 7860

# ANTHROPIC_API_KEY (optional) and SCAN_MODEL come from the host's environment.
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-7860}"]
