# Panduan Setup Cepat

## 1. Persiapan Cookies YouTube

```bash
# 1. Install extension "Get cookies.txt LOCALLY" di browser
# 2. Login ke YouTube
# 3. Export cookies
# 4. Simpan sebagai cookies.txt di root project
```

## 2. Jalankan dengan Docker

```bash
# Clone project
cd YTClipper

# Pastikan cookies.txt sudah ada di root folder

# Build dan jalankan
docker-compose up --build -d

# Lihat logs
docker-compose logs -f
```

## 3. Jalankan Frontend

```bash
cd frontend
npm install
npm run dev
```

## 4. Akses Aplikasi

- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs

## 5. Test

1. Buka http://localhost:3000
2. Paste URL YouTube
3. Klik "Buat Highlight"
4. Download hasil!

## Troubleshooting

### Download gagal?
- Cek cookies.txt valid
- Restart: `docker-compose restart backend worker`

### Transcription error?
- Ganti model: edit `backend/.env` → `WHISPER_MODEL=tiny`
- Restart service

### Port sudah dipakai?
- Edit `docker-compose.yml` untuk ganti port
