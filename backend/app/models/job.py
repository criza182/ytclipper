"""
Model data untuk Job
"""
from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum


class JobStatus(str, Enum):
    """Status job"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class JobStep(str, Enum):
    """Step pemrosesan job"""
    DOWNLOADING = "Mengunduh video dari YouTube..."
    EXTRACTING_AUDIO = "Mengekstrak audio..."
    TRANSCRIBING = "Mentranskrip audio..."
    ANALYZING = "Menganalisis highlight..."
    GENERATING = "Membuat klip highlight..."
    COMPLETED = "Selesai!"


class VideoMetadata(BaseModel):
    """Metadata video YouTube"""
    title: str
    duration: int  # dalam detik
    thumbnail: str
    channel: str


class Highlight(BaseModel):
    """Data highlight yang dipilih"""
    start: float  # waktu mulai dalam detik
    end: float  # waktu akhir dalam detik
    score: float  # skor 0-1
    text: str  # preview teks dari segment


class Job(BaseModel):
    """Model job untuk pembuatan highlight"""
    id: str
    status: JobStatus = JobStatus.PENDING
    progress: int = 0  # 0-100
    current_step: Optional[str] = None
    youtube_url: str
    metadata: Optional[VideoMetadata] = None
    transcript_source: Optional[str] = None  # "captions" or "transcription"
    highlight: Optional[Highlight] = None
    video_path: Optional[str] = None
    output_path: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    error: Optional[str] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class JobCreate(BaseModel):
    """Request untuk membuat job baru"""
    youtube_url: str
    duration_min: int = 30
    duration_max: int = 90


class JobResponse(BaseModel):
    """Response untuk job"""
    job_id: str
    status: JobStatus
    progress: int
    current_step: Optional[str]
    metadata: Optional[VideoMetadata]
    highlight: Optional[Highlight]
    error: Optional[str]
    download_url: Optional[str] = None
