# Dockerfile for FastAPI Backend

FROM python:3.10-slim

# Install system dependencies for Tesseract OCR, fitz (PyMuPDF), and building native extensions
RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    tesseract-ocr-hin \
    libmupdf-dev \
    gcc \
    g++ \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy and install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Pre-download the spaCy en_core_web_sm model
RUN python -m spacy download en_core_web_sm

# Copy backend source code
COPY . .

# Expose ports
EXPOSE 8000

# Start command
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
