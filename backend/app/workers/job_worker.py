"""
Background job worker untuk memproses video
"""
import os
import traceback
from pathlib import Path
from app.models import Job, JobStatus, JobStep, VideoMetadata, Highlight
from app.services.youtube_service import YouTubeService
from app.services.transcription_service import TranscriptionService
from app.services.highlight_service import HighlightService
from app.services.video_service import VideoService
from redis import Redis
from app.config import OUTPUTS_DIR, DEFAULT_HIGHLIGHT_MIN, DEFAULT_HIGHLIGHT_MAX, REDIS_URL


def process_job(job_data: dict) -> dict:
    """
    Process job untuk membuat highlight clip
    Args:
        job_data: dict dengan job information
    Returns:
        Updated job data
    """
    job_id = job_data['id']
    youtube_url = job_data['youtube_url']
    duration_min = job_data.get('duration_min', DEFAULT_HIGHLIGHT_MIN)
    duration_max = job_data.get('duration_max', DEFAULT_HIGHLIGHT_MAX)
    
    # Initialize Redis locally
    redis_conn = Redis.from_url(REDIS_URL)
    
    # Initialize services
    youtube_service = YouTubeService()
    transcription_service = TranscriptionService()
    highlight_service = HighlightService()
    video_service = VideoService()
    
    try:
        # Update status: Processing
        job_data['status'] = JobStatus.PROCESSING
        job_data['progress'] = 10
        job_data['current_step'] = JobStep.DOWNLOADING
        _update_job_in_redis(job_id, job_data, redis_conn)
        
        # 1. Download video (10% -> 30%)
        print(f"\n{'='*60}")
        print(f"🎬 JOB {job_id}: Memproses {youtube_url}")
        print(f"{'='*60}\n")
        
        video_path = youtube_service.download_video(youtube_url, job_id)
        job_data['video_path'] = video_path
        job_data['progress'] = 30
        _update_job_in_redis(job_id, job_data, redis_conn)
        
        # 2. Ekstrak metadata (30% -> 40%)
        metadata = youtube_service.get_metadata(youtube_url)
        job_data['metadata'] = metadata.dict()
        job_data['progress'] = 40
        job_data['current_step'] = JobStep.EXTRACTING_AUDIO
        _update_job_in_redis(job_id, job_data, redis_conn)
        
        # 3. Ambil transkrip (40% -> 60%)
        print(f"\n📝 Mengambil transkrip...")
        
        # Prioritas 1: Caption resmi
        captions = youtube_service.get_captions(youtube_url)
        
        if captions:
            transcript = captions
            job_data['transcript_source'] = 'captions'
            job_data['progress'] = 60
        else:
            # Prioritas 2: Transcribe dengan Whisper
            job_data['current_step'] = JobStep.TRANSCRIBING
            _update_job_in_redis(job_id, job_data, redis_conn)
            
            transcript = transcription_service.transcribe_video(video_path, language='auto')
            job_data['transcript_source'] = 'transcription'
            job_data['progress'] = 60
        
        _update_job_in_redis(job_id, job_data, redis_conn)
        
        # 4. Analisis highlight (60% -> 75%)
        job_data['current_step'] = JobStep.ANALYZING
        _update_job_in_redis(job_id, job_data, redis_conn)
        
        highlight = highlight_service.find_best_window(
            transcript, 
            min_duration=duration_min,
            max_duration=duration_max
        )
        
        if not highlight:
            raise Exception("Tidak dapat menemukan highlight yang sesuai")
        
        job_data['highlight'] = highlight.dict()
        job_data['progress'] = 75
        _update_job_in_redis(job_id, job_data, redis_conn)
        
        # 5. Generate klip (75% -> 95%)
        job_data['current_step'] = JobStep.GENERATING
        _update_job_in_redis(job_id, job_data, redis_conn)
        
        # Buat temp file untuk hasil cut
        temp_filename = f"{job_id}_temp.mp4"
        temp_path = OUTPUTS_DIR / temp_filename
        
        output_filename = f"{job_id}_highlight.mp4"
        output_path = OUTPUTS_DIR / output_filename
        
        # Step 1: Cut video ke highlight timeframe
        print(f"✂️ Step 1: Cutting video...")
        video_service.cut_video(
            video_path,
            str(temp_path),
            highlight.start,
            highlight.end
        )
        job_data['progress'] = 85
        _update_job_in_redis(job_id, job_data, redis_conn)
        
        # Step 2: Convert ke 9:16 vertical format
        print(f"📱 Step 2: Converting to 9:16 vertical...")
        video_service.convert_to_vertical(
            str(temp_path),
            str(output_path),
            crop_position="center"
        )
        
        # Cleanup temp file
        if temp_path.exists():
            os.remove(str(temp_path))
            print(f"🗑️ Cleaned up temp file: {temp_path}")
        
        job_data['progress'] = 95
        _update_job_in_redis(job_id, job_data, redis_conn)
        
        # Add metadata to final video
        video_service.add_metadata(
            str(output_path),
            title=f"Highlight: {metadata.title}",
            description=f"Highlight clip from {youtube_url}"
        )
        
        job_data['output_path'] = str(output_path)
        job_data['progress'] = 98
        _update_job_in_redis(job_id, job_data, redis_conn)
        
        # 6. Selesai (98% -> 100%)
        job_data['status'] = JobStatus.COMPLETED
        job_data['progress'] = 100
        job_data['current_step'] = JobStep.COMPLETED
        from datetime import datetime
        job_data['completed_at'] = datetime.now().isoformat()
        _update_job_in_redis(job_id, job_data, redis_conn)
        
        print(f"\n{'='*60}")
        print(f"✅ JOB {job_id}: SELESAI!")
        print(f"📦 Output: {output_path}")
        print(f"{'='*60}\n")
        
        return job_data
        
    except Exception as e:
        # Error handling
        error_msg = str(e)
        print(f"\n❌ ERROR: {error_msg}")
        traceback.print_exc()
        
        job_data['status'] = JobStatus.FAILED
        job_data['error'] = error_msg
        job_data['current_step'] = None
        _update_job_in_redis(job_id, job_data, redis_conn)
        
        # Cleanup file jika gagal
        if job_data.get('video_path') and os.path.exists(job_data['video_path']):
            try:
                os.remove(job_data['video_path'])
            except:
                pass
        
        return job_data


def _update_job_in_redis(job_id: str, job_data: dict, redis_conn):
    """Helper untuk update job di Redis"""
    import json
    redis_conn.set(f"job:{job_id}", json.dumps(job_data))
