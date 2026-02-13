FROM python:3.11-slim

# Install ffmpeg dan dependencies sistem
RUN apt-get update && apt-get install -y \
    ffmpeg \
    wget \
    nodejs \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Download faster-whisper model saat build (opsional, untuk mempercepat startup)
RUN python -c "from faster_whisper import WhisperModel; WhisperModel('base', device='cpu', compute_type='int8')"

# Copy aplikasi
COPY . .

# Buat direktori data
RUN mkdir -p data/downloads data/outputs && chmod -R 777 data

# Expose port
EXPOSE 8000

# Run aplikasi
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
