"""
Job management API endpoints
"""
import json
import uuid
import os
from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from redis import Redis
from rq import Queue
from datetime import datetime

from app.models import JobCreate, JobResponse, Job, JobStatus, VideoMetadata, Highlight
from app.config import REDIS_URL, OUTPUTS_DIR
from app.workers.job_worker import process_job

router = APIRouter(prefix="/api/jobs", tags=["jobs"])

# Initialize Redis dan RQ
redis_conn = Redis.from_url(REDIS_URL)
job_queue = Queue('ytclipper', connection=redis_conn)


@router.post("", response_model=JobResponse)
async def create_job(job_create: JobCreate):
    """
    Buat job baru untuk generate highlight
    """
    # Generate job ID
    job_id = str(uuid.uuid4())
    
    # Validate YouTube URL
    if not ("youtube.com/watch" in job_create.youtube_url or "youtu.be/" in job_create.youtube_url):
        raise HTTPException(
            status_code=400,
            detail="URL YouTube tidak valid. Gunakan format: https://youtube.com/watch?v=... atau https://youtu.be/..."
        )
    
    # Buat job data
    job_data = {
        'id': job_id,
        'status': JobStatus.PENDING,
        'progress': 0,
        'current_step': None,
        'youtube_url': job_create.youtube_url,
        'duration_min': job_create.duration_min,
        'duration_max': job_create.duration_max,
        'metadata': None,
        'transcript_source': None,
        'highlight': None,
        'video_path': None,
        'output_path': None,
        'created_at': datetime.now().isoformat(),
        'completed_at': None,
        'error': None
    }
    
    # Simpan ke Redis
    redis_conn.set(f"job:{job_id}", json.dumps(job_data))
    
    # Enqueue job ke RQ
    job_queue.enqueue(
        process_job,
        job_data,
        job_id=job_id,
        job_timeout='30m'  # Timeout 30 menit
    )
    
    print(f"✅ Job {job_id} dibuat dan dienqueue")
    
    return JobResponse(
        job_id=job_id,
        status=JobStatus.PENDING,
        progress=0,
        current_step="Menunggu antrian...",
        metadata=None,
        highlight=None,
        error=None,
        download_url=None
    )


@router.get("/{job_id}", response_model=JobResponse)
async def get_job_status(job_id: str):
    """
    Dapatkan status job
    """
    job_data = redis_conn.get(f"job:{job_id}")
    
    if not job_data:
        raise HTTPException(status_code=404, detail="Job tidak ditemukan")
    
    job_dict = json.loads(job_data)
    
    # Build download URL jika sudah selesai
    download_url = None
    if job_dict['status'] == JobStatus.COMPLETED and job_dict.get('output_path'):
        download_url = f"/api/jobs/{job_id}/download"
    
    # Parse metadata dan highlight jika ada
    metadata = VideoMetadata(**job_dict['metadata']) if job_dict.get('metadata') else None
    highlight = Highlight(**job_dict['highlight']) if job_dict.get('highlight') else None
    
    return JobResponse(
        job_id=job_id,
        status=job_dict['status'],
        progress=job_dict['progress'],
        current_step=job_dict.get('current_step'),
        metadata=metadata,
        highlight=highlight,
        error=job_dict.get('error'),
        download_url=download_url
    )


@router.get("/{job_id}/download")
async def download_clip(job_id: str):
    """
    Download video clip yang sudah selesai
    """
    job_data = redis_conn.get(f"job:{job_id}")
    
    if not job_data:
        raise HTTPException(status_code=404, detail="Job tidak ditemukan")
    
    job_dict = json.loads(job_data)
    
    if job_dict['status'] != JobStatus.COMPLETED:
        raise HTTPException(
            status_code=400, 
            detail=f"Job belum selesai. Status: {job_dict['status']}"
        )
    
    output_path = job_dict.get('output_path')
    if not output_path or not os.path.exists(output_path):
        raise HTTPException(status_code=404, detail="File output tidak ditemukan")
    
    # Get metadata for filename
    metadata = job_dict.get('metadata', {})
    title = metadata.get('title', 'highlight')
    
    # Sanitize filename
    safe_title = "".join([c for c in title if c.isalnum() or c in (' ', '-', '_')])[:50]
    filename = f"{safe_title}_highlight.mp4"
    
    return FileResponse(
        output_path,
        media_type='video/mp4',
        filename=filename
    )


@router.delete("/{job_id}")
async def delete_job(job_id: str):
    """
    Hapus job dan file terkait
    """
    job_data = redis_conn.get(f"job:{job_id}")
    
    if not job_data:
        raise HTTPException(status_code=404, detail="Job tidak ditemukan")
    
    job_dict = json.loads(job_data)
    
    # Hapus file jika ada
    for path_key in ['video_path', 'output_path']:
        path = job_dict.get(path_key)
        if path and os.path.exists(path):
            try:
                os.remove(path)
                print(f"🗑️ Dihapus: {path}")
            except Exception as e:
                print(f"⚠️ Gagal menghapus {path}: {e}")
    
    # Hapus dari Redis
    redis_conn.delete(f"job:{job_id}")
    
    return {"message": "Job berhasil dihapus", "job_id": job_id}
