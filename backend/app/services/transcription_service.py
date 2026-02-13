"""
Service untuk transkripsi audio menggunakan faster-whisper
"""
import os
import ffmpeg
from pathlib import Path
from typing import List, Dict, Any
from faster_whisper import WhisperModel
from app.config import WHISPER_MODEL


class TranscriptionService:
    """Service untuk transkripsi audio dari video"""
    
    def __init__(self):
        # Load model faster-whisper (lazy loading)
        self.model = None
        self.model_name = WHISPER_MODEL
    
    def _ensure_model_loaded(self):
        """Load model jika belum di-load"""
        if self.model is None:
            print(f"📦 Loading Whisper model '{self.model_name}'...")
            # Gunakan compute_type int8 untuk kecepatan di CPU
            self.model = WhisperModel(self.model_name, device="cpu", compute_type="int8")
            print(f"✅ Whisper model loaded")
    
    def extract_audio(self, video_path: str, audio_path: str) -> str:
        """
        Ekstrak audio dari video menggunakan ffmpeg
        Returns: path ke file audio
        """
        try:
            print(f"🎵 Mengekstrak audio dari video...")
            
            # Extract audio dengan sample rate 16kHz untuk Whisper
            (
                ffmpeg
                .input(video_path)
                .output(
                    audio_path,
                    acodec='pcm_s16le',
                    ac=1,  # mono
                    ar='16000'  # 16kHz sample rate
                )
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True, quiet=True)
            )
            
            print(f"✅ Audio berhasil diekstrak: {audio_path}")
            return audio_path
            
        except ffmpeg.Error as e:
            error_msg = e.stderr.decode() if e.stderr else str(e)
            raise Exception(f"Gagal mengekstrak audio: {error_msg}")
    
    def transcribe(self, audio_path: str, language: str = "id") -> List[Dict[str, Any]]:
        """
        Transkripsi audio menggunakan faster-whisper
        Returns: List of {"start": float, "end": float, "text": str}
        """
        self._ensure_model_loaded()
        
        # Cek size file audio (minimal 10KB agar tidak kosong)
        if not os.path.exists(audio_path) or os.path.getsize(audio_path) < 10000:
            raise Exception("File audio hasil ekstraksi kosong atau terlalu kecil (mungkin video tidak memiliki stream audio yang valid)")

        try:
            print(f"🎤 Memulai transkripsi audio (bahasa: {language})...")
            
            # Transcribe
            # Note: vad_filter dimatikan agar lebih robust untuk video musik/bising
            segments, info = self.model.transcribe(
                audio_path,
                language=language if language != "auto" else None,
                beam_size=5,
                word_timestamps=True,
                vad_filter=False, 
            )
            
            print(f"🌐 Bahasa terdeteksi: {info.language} (probabilitas: {info.language_probability:.2f})")
            
            # Convert segments ke list dan tangkap error jika ada
            try:
                segments_list = list(segments)
            except Exception as seg_e:
                print(f"⚠️ Error saat iterasi segmen: {str(seg_e)}")
                return []

            if not segments_list:
                print("⚠️ Tidak ada ucapan terdeteksi dalam audio.")
                return []
            
            # Convert segments ke format yang kita perlukan
            transcript = []
            for segment in segments_list:
                transcript.append({
                    'start': segment.start,
                    'end': segment.end,
                    'text': segment.text.strip()
                })
            
            print(f"✅ Transkripsi selesai: {len(transcript)} segmen")
            return transcript
            
        except Exception as e:
            raise Exception(f"Gagal mentranskrip audio: {str(e)}")
    
    def transcribe_video(self, video_path: str, language: str = "id") -> List[Dict[str, Any]]:
        """
        Convenience method: ekstrak audio dan transkripsi sekaligus
        """
        # Buat temp audio file
        audio_path = str(Path(video_path).with_suffix('.wav'))
        
        try:
            # Ekstrak audio
            self.extract_audio(video_path, audio_path)
            
            # Transkripsi
            transcript = self.transcribe(audio_path, language)
            
            return transcript
            
        finally:
            # Cleanup audio file
            if os.path.exists(audio_path):
                os.remove(audio_path)
                print(f"🗑️ File audio temporary dihapus")
