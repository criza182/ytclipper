"""
Cleanup worker untuk menghapus file lama
"""
import os
import time
from pathlib import Path
from datetime import datetime, timedelta
from app.config import DOWNLOADS_DIR, OUTPUTS_DIR, CLEANUP_INTERVAL


def cleanup_old_files(max_age_hours: int = 24):
    """
    Hapus file yang lebih tua dari max_age_hours
    """
    print(f"\n🧹 Menjalankan cleanup worker...")
    
    max_age = timedelta(hours=max_age_hours)
    now = datetime.now()
    
    deleted_count = 0
    
    # Cleanup downloads dan outputs
    for directory in [DOWNLOADS_DIR, OUTPUTS_DIR]:
        if not directory.exists():
            continue
        
        for file_path in directory.iterdir():
            if file_path.is_file():
                # Cek umur file
                file_age = now - datetime.fromtimestamp(file_path.stat().st_mtime)
                
                if file_age > max_age:
                    try:
                        file_path.unlink()
                        deleted_count += 1
                        print(f"   🗑️ Dihapus: {file_path.name} (umur: {file_age})")
                    except Exception as e:
                        print(f"   ⚠️ Gagal menghapus {file_path.name}: {e}")
    
    print(f"✅ Cleanup selesai. {deleted_count} file dihapus.\n")
    return deleted_count


def run_cleanup_worker():
    """
    Jalankan cleanup worker secara periodik
    """
    print(f"🚀 Cleanup worker started. Interval: {CLEANUP_INTERVAL}s")
    
    while True:
        try:
            cleanup_old_files()
            time.sleep(CLEANUP_INTERVAL)
        except KeyboardInterrupt:
            print("\n👋 Cleanup worker stopped")
            break
        except Exception as e:
            print(f"❌ Error di cleanup worker: {e}")
            time.sleep(60)  # Tunggu 1 menit sebelum retry


if __name__ == "__main__":
    run_cleanup_worker()
