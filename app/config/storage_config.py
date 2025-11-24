import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class StorageConfig:
    BASE_DIR = Path(__file__).parent.parent.parent
    
    TEMP_STORAGE = BASE_DIR / os.getenv("TEMP_STORAGE_DIR", "temp_storage")
    TEMP_IMAGES = TEMP_STORAGE / "images"
    RETRY_QUEUE = TEMP_STORAGE / "retry_queue"
    
    CLEANUP_DAYS = int(os.getenv("TEMP_CLEANUP_DAYS", "7"))
    
    @classmethod
    def ensure_dirs(cls):
        cls.TEMP_IMAGES.mkdir(parents=True, exist_ok=True)
        cls.RETRY_QUEUE.mkdir(parents=True, exist_ok=True)
