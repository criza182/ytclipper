"""
RQ Worker untuk memproses background jobs
Jalankan dengan: rq worker ytclipper --with-scheduler
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from redis import Redis
from rq import Worker, Queue
from app.config import REDIS_URL

# Connect to Redis
redis_conn = Redis.from_url(REDIS_URL)

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🔨 Starting RQ Worker - ytclipper queue")
    print("="*60 + "\n")
    
    # In RQ 2.0.0, pass connection directly to the worker
    worker = Worker(['ytclipper'], connection=redis_conn)
    worker.work()
