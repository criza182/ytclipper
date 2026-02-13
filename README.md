# YTClipper - Generator Klip Highlight YouTube 🎬

Generator klip highlight otomatis dari video YouTube menggunakan AI. Sistem mengunduh video dengan cookies, mentranskrip audio menggunakan faster-whisper, menganalisis konten dengan algoritma heuristik, dan membuat klip highlight terbaik.

## ✨ Fitur

- 🎥 **Download Video YouTube** - Menggunakan yt-dlp dengan cookies untuk akses penuh
- 🎤 **Transkripsi AI** - faster-whisper untuk transcribe audio (gratis & open-source)
- 🧠 **Deteksi Highlight Cerdas** - Algoritma multi-faktor:
  - Deteksi kata kunci (Indonesia & Inggris)
  - Analisis kepadatan informasi
  - Deteksi jeda dan pergeseran topik
- ⚡ **Processing Cepat** - Background job dengan Redis Queue
- 🎨 **UI Modern** - Next.js dengan glassmorphism design
- 🌐 **100% Bahasa Indonesia** - Semua UI dan pesan dalam bahasa Indonesia

## 📋 Prerequisite

- Docker & Docker Compose
- File `cookies.txt` dari browser (untuk download YouTube)
- minimum 4GB RAM (untuk model Whisper)

## 🚀 Quick Start

### 1. Clone Repository

```bash
git clone <repo-url>
cd YTClipper
```

### 2. Setup Cookies YouTube

Untuk mendownload video dari YouTube, Anda perlu file `cookies.txt`:

#### Cara Mendapatkan Cookies:

1. Install extension browser **"Get cookies.txt LOCALLY"**
   - Chrome: [Chrome Web Store](https://chrome.google.com/webstore/detail/get-cookiestxt-locally/cclelndahbckbenkjhflpdbgdldlbecc)
   - Firefox: [Firefox Add-ons](https://addons.mozilla.org/en-US/firefox/addon/cookies-txt/)

2. Buka YouTube dan **login ke akun Anda**

3. Klik icon extension dan pilih **"Export"**

4. Simpan file sebagai `cookies.txt` di **root folder project** (sejajar dengan docker-compose.yml)

> ⚠️ **Penting:** File cookies ini bersifat pribadi. Jangan bagikan ke siapapun!

### 3. Setup Environment (Backend)

```bash
cd backend
cp .env.example .env
```

Edit `.env` jika perlu (default sudah OK untuk development).

### 4. Setup Environment (Frontend)

```bash
cd frontend
cp .env.local.example .env.local
```

### 5. Jalankan dengan Docker

```bash
# Build dan jalankan semua service
docker-compose up --build

# Atau jalankan di background
docker-compose up -d
```

Service yang berjalan:
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Redis**: localhost:6379
- **RQ Worker**: Background processing
- **Cleanup Worker**: Auto-delete file lama

### 6. Jalankan Frontend (Development)

```bash
cd frontend
npm install
npm run dev
```

Frontend akan berjalan di: http://localhost:3000

## 📱 Cara Penggunaan

1. Buka http://localhost:3000
2. Paste URL video YouTube
3. Atur durasi highlight yang diinginkan (30-90 detik)
4. Klik **"Buat Highlight"**
5. Tunggu proses selesai (akan ada progress bar)
6. Download klip highlight Anda! 🎉

## 🏗️ Arsitektur

```
YTClipper/
├── backend/                 # FastAPI Backend
│   ├── app/
│   │   ├── api/            # REST API endpoints
│   │   ├── models/         # Pydantic models
│   │   ├── services/       # Business logic
│   │   │   ├── youtube_service.py      # Download & metadata
│   │   │   ├── transcription_service.py # faster-whisper
│   │   │   ├── highlight_service.py    # AI detection
│   │   │   └── video_service.py        # ffmpeg processing
│   │   ├── workers/        # Background jobs
│   │   ├── config.py       # Configuration
│   │   └── main.py         # FastAPI app
│   ├── data/               # Video storage (created auto)
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/               # Next.js Frontend
│   ├── app/               # App Router
│   ├── components/        # React components
│   ├── lib/              # API client
│   └── package.json
│
├── docker-compose.yml     # Docker orchestration
├── cookies.txt           # YOUR YouTube cookies (gitignored)
└── README.md
```

## 🔧 Manual Setup (Tanpa Docker)

### Backend

```bash
cd backend

# Buat virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install ffmpeg
# Ubuntu: sudo apt install ffmpeg
# macOS: brew install ffmpeg
# Windows: download from ffmpeg.org

# Setup environment
cp .env.example .env

# Jalankan Redis (di terminal terpisah)
redis-server

# Jalankan backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Jalankan worker (di terminal terpisah)
python worker.py

# Jalankan cleanup worker (opsional, di terminal terpisah)
python -m app.workers.cleanup_worker
```

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Setup environment
cp .env.local.example .env.local

# Jalankan dev server
npm run dev
```

## 📚 API Documentation

Setelah backend berjalan, buka:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Endpoints Utama

#### `POST /api/jobs`
Buat job baru untuk generate highlight

**Request:**
```json
{
  "youtube_url": "https://youtube.com/watch?v=...",
  "duration_min": 30,
  "duration_max": 90
}
```

**Response:**
```json
{
  "job_id": "uuid",
  "status": "pending",
  "progress": 0,
  "current_step": "Menunggu antrian..."
}
```

#### `GET /api/jobs/{job_id}`
Cek status job

**Response:**
```json
{
  "job_id": "uuid",
  "status": "completed",
  "progress": 100,
  "metadata": {
    "title": "Video Title",
    "duration": 600,
    "thumbnail": "https://...",
    "channel": "Channel Name"
  },
  "highlight": {
    "start": 120.5,
    "end": 180.2,
    "score": 0.87,
    "text": "Preview teks highlight..."
  },
  "download_url": "/api/jobs/{job_id}/download"
}
```

#### `GET /api/jobs/{job_id}/download`
Download klip highlight

## ⚙️ Konfigurasi

### Environment Variables (Backend)

| Variable | Default | Deskripsi |
|----------|---------|-----------|
| `REDIS_URL` | `redis://localhost:6379` | URL Redis server |
| `MAX_VIDEO_LENGTH` | `3600` | Durasi video maksimum (detik) |
| `MAX_DOWNLOAD_SIZE` | `2147483648` | Ukuran download max (2GB) |
| `CLEANUP_INTERVAL` | `86400` | Interval cleanup (24 jam) |
| `RATE_LIMIT` | `10/minute` | Rate limit per IP |
| `COOKIES_FILE` | `./cookies.txt` | Path file cookies |
| `WHISPER_MODEL` | `base` | Model Whisper (tiny/base/small/medium) |
| `DEFAULT_HIGHLIGHT_MIN` | `30` | Durasi minimum highlight |
| `DEFAULT_HIGHLIGHT_MAX` | `90` | Durasi maksimum highlight |

### Model Whisper

Tersedia beberapa ukuran model:
- `tiny` - Paling cepat, akurasi rendah (~140MB)
- `base` - **Recommended** - Balance speed & accuracy (~290MB)
- `small` - Lebih akurat, lebih lambat (~967MB)
- `medium` - Sangat akurat, butuh RAM besar (~3GB)

Edit di `.env`: `WHISPER_MODEL=base`

## 🐛 Troubleshooting

### Video tidak bisa didownload

**Penyebab:** File `cookies.txt` tidak valid atau expired

**Solusi:**
1. Export ulang cookies dari browser
2. Pastikan sudah login ke YouTube
3. Copy file `cookies.txt` ke root project
4. Restart service: `docker-compose restart`

### Transcription gagal

**Penyebab:** RAM tidak cukup atau model terlalu besar

**Solusi:**
1. Ganti ke model lebih kecil: `WHISPER_MODEL=tiny`
2. Pastikan minimal 4GB RAM tersedia
3. Close aplikasi lain yang memakan RAM

### Port sudah digunakan

**Penyebab:** Port 8000 atau 3000 sudah terpakai

**Solusi:**
```bash
# Cek process yang pakai port
# Windows
netstat -ano | findstr :8000

# Linux/Mac
lsof -i :8000

# Atau ubah port di docker-compose.yml
```

### RQ Worker tidak jalan

**Penyebab:** Redis tidak running atau koneksi error

**Solusi:**
```bash
# Cek status Redis
docker-compose logs redis

# Restart semua service
docker-compose down
docker-compose up -d
```

## 📊 Performance

### Estimasi Waktu Processing

| Durasi Video | Download | Transcribe | Highlight | Total |
|--------------|----------|------------|-----------|-------|
| 5 menit      | ~30s     | ~45s       | ~5s       | **~1.5 menit** |
| 15 menit     | ~1min    | ~2min      | ~10s      | **~3 menit** |
| 30 menit     | ~2min    | ~4min      | ~15s      | **~6 menit** |
| 60 menit     | ~4min    | ~8min      | ~20s      | **~12 menit** |

*Catatan: Waktu tergantung pada koneksi internet, CPU, dan model Whisper yang digunakan*

## 🔒 Keamanan & Privacy

- ✅ Cookies disimpan lokal, tidak dibagikan
- ✅ File video otomatis dihapus setelah 24 jam
- ✅ Rate limiting untuk mencegah abuse
- ✅ Validasi input untuk menghindari injection
- ✅ No tracking, no analytics

## 📝 License

MIT License - Silakan digunakan untuk keperluan apapun!

## 🤝 Contributing

Kontribusi sangat welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests

## 💡 Tips & Tricks

### Mendapatkan Highlight Terbaik

1. **Gunakan video dengan audio jernih** - Kualitas transcription tergantung kualitas audio
2. **Video educational/tutorial** - Algoritma dioptimalkan untuk konten informatif
3. **Bahasa Indonesia atau Inggris** - Keyword detection mendukung kedua bahasa
4. **Durasi 5-30 menit** - Optimal untuk mendapatkan highlight yang meaningful

### Optimasi Performance

1. **Gunakan model Whisper `base`** untuk balance speed & accuracy
2. **Limit durasi video** untuk processing lebih cepat
3. **Run di server** dengan CPU lebih powerful untuk transcription lebih cepat

## 🙏 Credits

Dibuat dengan ❤️ menggunakan:
- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [Next.js](https://nextjs.org/) - React framework
- [faster-whisper](https://github.com/guillaumekln/faster-whisper) - Efficient Whisper implementation
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - YouTube video downloader
- [FFmpeg](https://ffmpeg.org/) - Video processing
- [Redis Queue](https://python-rq.org/) - Background job processing

---

**Selamat membuat klip highlight! 🎬✨**
