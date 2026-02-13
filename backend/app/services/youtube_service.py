"""
Service untuk download dan ekstraksi metadata YouTube
"""
import os
import yt_dlp
from pathlib import Path
from typing import Optional, Dict, List, Any
from app.config import COOKIES_FILE, DOWNLOADS_DIR, MAX_VIDEO_LENGTH, MAX_DOWNLOAD_SIZE
from app.models import VideoMetadata


class YouTubeService:
    """Service untuk menangani download video YouTube dan ekstraksi metadata"""
    
    def __init__(self):
        self.cookies_file = COOKIES_FILE
    
    def get_metadata(self, url: str) -> VideoMetadata:
        """
        Ambil metadata video tanpa download
        """
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'skip_download': True,
            'extractor_args': {
                'youtube': {
                    'player_client': ['android', 'ios', 'tv', 'web'],
                }
            },
        }
        
        # Gunakan cookies jika ada
        if self.cookies_file and os.path.exists(self.cookies_file):
            ydl_opts['cookiefile'] = self.cookies_file
        
        try:
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=False)
            except Exception as e:
                # Fallback: Coba tanpa cookies
                if 'cookiefile' in ydl_opts:
                    print("🔄 get_metadata: Mencoba TANPA cookies...")
                    opts_no_cookies = ydl_opts.copy()
                    del opts_no_cookies['cookiefile']
                    with yt_dlp.YoutubeDL(opts_no_cookies) as ydl_no_cookies:
                        info = ydl_no_cookies.extract_info(url, download=False)
                else:
                    raise e
                
            # Validasi durasi
            duration = info.get('duration', 0)
            if duration > MAX_VIDEO_LENGTH:
                raise ValueError(f"Video terlalu panjang. Maksimum {MAX_VIDEO_LENGTH//60} menit, video ini {duration//60} menit")
            
            return VideoMetadata(
                title=info.get('title', 'Unknown'),
                duration=duration,
                thumbnail=info.get('thumbnail', ''),
                channel=info.get('channel', info.get('uploader', 'Unknown'))
            )
        except Exception as e:
            raise Exception(f"Gagal mengambil metadata: {str(e)}")
    
    def download_video(self, url: str, job_id: str) -> str:
        """
        Download video YouTube menggunakan cookies
        Returns: path ke file video yang didownload
        """
        output_path = DOWNLOADS_DIR / f"{job_id}.mp4"
        
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'merge_output_format': 'mp4',
            'outtmpl': f"{output_path.with_suffix('')}.%(ext)s",
            'quiet': False,
            'no_warnings': False,
            'max_filesize': MAX_DOWNLOAD_SIZE,
            'noplaylist': True,
            'extractor_args': {
                'youtube': {
                    'player_client': ['android', 'ios', 'tv', 'web'],
                }
            },
        }
        
        print(f"DEBUG: DOWNLOADS_DIR is {DOWNLOADS_DIR}")
        print(f"DEBUG: Target output_path is {output_path}")
        
        # Gunakan cookies jika ada dan valid
        if self.cookies_file and os.path.exists(self.cookies_file):
            ydl_opts['cookiefile'] = self.cookies_file
            print(f"📁 Menggunakan cookies dari: {self.cookies_file}")
        else:
            print(f"⚠️ File cookies tidak ditemukan di: {self.cookies_file or 'None'}. Download mungkin gagal untuk video private/restricted.")
        
        try:
            print(f"📥 Mengunduh video dari: {url}")
            
            # Coba Pertama: Dengan cookies (jika ada) dan format spesifik
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])
            except Exception as e:
                print(f"⚠️ Percobaan pertama gagal: {str(e)}")
                
                # Coba Kedua: Tanpa cookies (jika sebelumnya pakai dan gagal)
                if 'cookiefile' in ydl_opts:
                    print("🔄 Mencoba TANPA cookies...")
                    opts_no_cookies = ydl_opts.copy()
                    del opts_no_cookies['cookiefile']
                    try:
                        with yt_dlp.YoutubeDL(opts_no_cookies) as ydl_no_cookies:
                            ydl_no_cookies.download([url])
                    except Exception as e2:
                        print(f"⚠️ Percobaan tanpa cookies juga gagal: {str(e2)}")
                        # Teruskan ke fallback terakhir
                        raise e2
                else:
                    raise e

        except Exception as e:
            # Fallback Terakhir: Format 'best' paling dasar
            print("🔄 Mencoba dengan format fallback 'best'...")
            ydl_opts['format'] = 'best'
            # Coba lagi tanpa cookies juga di fallback terakhir jika perlu
            if 'cookiefile' in ydl_opts:
                del ydl_opts['cookiefile']
                
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl_fallback:
                    ydl_fallback.download([url])
            except Exception as final_e:
                raise Exception(f"Semua metode download gagal: {str(final_e)}")

        # Verifikasi hasil download
        if output_path.exists():
            return str(output_path)
        
        # Cari file yang mungkin didownload yt-dlp dengan extension berbeda atau tanpa extension
        base_name = output_path.with_suffix('')
        
        # 1. Cek file tanpa extension (kejadian nyata)
        if base_name.exists() and not base_name.is_dir():
            print(f"🔧 Menemukan file tanpa extension, me-rename ke .mp4...")
            base_name.rename(output_path)
            return str(output_path)
            
        # 2. Cek dengan berbagai extension
        for ext in ['.mp4', '.webm', '.mkv', '.3gp', '.flv']:
            possible_path = base_name.with_suffix(ext)
            if possible_path.exists():
                print(f"🔧 Menemukan file dengan extension {ext}, me-rename ke .mp4...")
                try:
                    possible_path.rename(output_path)
                except Exception as rename_err:
                    print(f"⚠️ Gagal rename: {rename_err}")
                    return str(possible_path)
                return str(output_path)
        
        raise Exception("File video tidak ditemukan setelah download")
    
    def get_captions(self, url: str) -> Optional[List[Dict[str, Any]]]:
        """
        Ambil caption/subtitle resmi dari video YouTube
        Returns: List of {"start": float, "end": float, "text": str} atau None
        """
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'skip_download': True,
            'writesubtitles': True,
            'writeautomaticsub': True,
            'subtitleslangs': ['id', 'en'],  # Prioritas bahasa Indonesia, fallback English
        }
        
        if self.cookies_file and os.path.exists(self.cookies_file):
            ydl_opts['cookiefile'] = self.cookies_file
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                # Cek apakah ada subtitles
                subtitles = info.get('subtitles', {})
                automatic_captions = info.get('automatic_captions', {})
                
                # Prioritas: manual subtitles Indonesia > English > auto Indonesia > auto English
                caption_data = None
                if 'id' in subtitles:
                    caption_data = subtitles['id']
                elif 'en' in subtitles:
                    caption_data = subtitles['en']
                elif 'id' in automatic_captions:
                    caption_data = automatic_captions['id']
                elif 'en' in automatic_captions:
                    caption_data = automatic_captions['en']
                
                if caption_data:
                    # Ambil format json3 yang berisi timestamp
                    for fmt in caption_data:
                        if fmt.get('ext') == 'json3':
                            # Download dan parse caption
                            caption_url = fmt.get('url')
                            if caption_url:
                                import requests
                                response = requests.get(caption_url)
                                caption_json = response.json()
                                
                                # Parse ke format yang kita perlukan
                                segments = []
                                for event in caption_json.get('events', []):
                                    if 'segs' in event:
                                        start_time = event.get('tStartMs', 0) / 1000
                                        duration = event.get('dDurationMs', 0) / 1000
                                        text = ''.join([seg.get('utf8', '') for seg in event['segs']])
                                        
                                        if text.strip():
                                            segments.append({
                                                'start': start_time,
                                                'end': start_time + duration,
                                                'text': text.strip()
                                            })
                                
                                if segments:
                                    print(f"✅ Caption ditemukan: {len(segments)} segmen")
                                    return segments
                
                print("⚠️ Tidak ada caption tersedia. Akan menggunakan transcription.")
                return None
                
        except Exception as e:
            print(f"⚠️ Error saat mengambil caption: {str(e)}")
            return None
