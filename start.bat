@echo off
echo ========================================
echo YTClipper - Setup dan Jalankan
echo ========================================
echo.

echo [1/5] Memeriksa Docker Desktop...
docker --version
if errorlevel 1 (
    echo ERROR: Docker tidak terdeteksi!
    echo Pastikan Docker Desktop sudah berjalan.
    pause
    exit /b 1
)
echo ✓ Docker terdeteksi
echo.

echo [2/5] Memeriksa file cookies.txt...
if not exist "cookies.txt" (
    echo WARNING: cookies.txt tidak ditemukan!
    echo File placeholder akan dibuat. Silakan isi dengan cookies dari browser Anda.
    echo Lihat README.md untuk panduan lengkap.
    echo.
) else (
    echo ✓ cookies.txt ditemukan
)
echo.

echo [3/5] Membangun Docker images...
docker-compose build
if errorlevel 1 (
    echo ERROR: Docker build gagal!
    pause
    exit /b 1
)
echo ✓ Build berhasil
echo.

echo [4/5] Menjalankan containers...
docker-compose up -d
if errorlevel 1 (
    echo ERROR: Gagal menjalankan containers!
    pause
    exit /b 1
)
echo ✓ Containers berjalan
echo.

echo [5/5] Memeriksa status containers...
docker-compose ps
echo.

echo ========================================
echo ✓ Backend sudah berjalan!
echo ========================================
echo.
echo Backend API: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo Redis: localhost:6379
echo.
echo Lihat logs:
echo   docker-compose logs -f
echo.
echo Untuk frontend, buka terminal baru dan jalankan:
echo   cd frontend
echo   npm install
echo   npm run dev
echo.
echo Frontend akan berjalan di: http://localhost:3000
echo.
pause
