"""
Konfigurasi aplikasi YTClipper
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DOWNLOADS_DIR = DATA_DIR / "downloads"
OUTPUTS_DIR = DATA_DIR / "outputs"

# Buat direktori jika belum ada dengan permission yang cukup
DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

# Tambahan: Pastikan folder bisa ditulis oleh user mana pun di Docker
# Ini membantu jika ada mismatch antara UID/GID host dan container
try:
    if os.name != 'nt':  # chmod doesn't work the same on Windows host
        os.chmod(DATA_DIR, 0o777)
        os.chmod(DOWNLOADS_DIR, 0o777)
        os.chmod(OUTPUTS_DIR, 0o777)
except:
    pass

# Redis
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

# Video Processing
MAX_VIDEO_LENGTH = int(os.getenv("MAX_VIDEO_LENGTH", "3600"))  # 60 menit
MAX_DOWNLOAD_SIZE = int(os.getenv("MAX_DOWNLOAD_SIZE", "2147483648"))  # 2GB

# Cleanup
CLEANUP_INTERVAL = int(os.getenv("CLEANUP_INTERVAL", "86400"))  # 24 jam

# Rate Limiting
RATE_LIMIT = os.getenv("RATE_LIMIT", "10/minute")

# Cookies
COOKIES_FILE = os.getenv("COOKIES_FILE", str(BASE_DIR / "cookies.txt"))

# Whisper
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")

# Highlight Duration
DEFAULT_HIGHLIGHT_MIN = int(os.getenv("DEFAULT_HIGHLIGHT_MIN", "30"))
DEFAULT_HIGHLIGHT_MAX = int(os.getenv("DEFAULT_HIGHLIGHT_MAX", "90"))

# CORS
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")
