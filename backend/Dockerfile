FROM python:3.11-slim

# System dependencies for the optional OCR stack
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-eng \
    poppler-utils \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt requirements-ai.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-ai.txt

COPY app ./app
COPY scripts ./scripts
COPY tests ./tests

RUN mkdir -p uploads

EXPOSE 8000

# No --reload in containers; JWT_SECRET_KEY must be provided via environment.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
