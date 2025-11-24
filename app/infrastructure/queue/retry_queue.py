import json
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional
import aiofiles
from app.config.storage_config import StorageConfig
from app.config.logger import get_logger

logger = get_logger(__name__)

class RetryQueue:
    
    @staticmethod
    async def enqueue_task(image_id: int, temp_path: str, report_id: int) -> str:
        task_id = uuid.uuid4().hex
        task_data = {
            "task_id": task_id,
            "image_id": image_id,
            "temp_path": temp_path,
            "report_id": report_id,
            "created_at": datetime.utcnow().isoformat(),
            "retry_count": 0,
            "status": "pending",
            "last_retry": None,
            "next_retry": datetime.utcnow().isoformat()
        }
        
        task_file = StorageConfig.RETRY_QUEUE / f"{task_id}.json"
        async with aiofiles.open(task_file, 'w') as f:
            await f.write(json.dumps(task_data, indent=2))
        
        logger.info(f"Enqueued task {task_id} for image {image_id}")
        return task_id
    
    @staticmethod
    async def get_pending_tasks() -> List[Dict[str, Any]]:
        tasks = []
        queue_dir = StorageConfig.RETRY_QUEUE
        
        if not queue_dir.exists():
            return tasks
        
        for task_file in queue_dir.glob("*.json"):
            try:
                async with aiofiles.open(task_file, 'r') as f:
                    content = await f.read()
                    task_data = json.loads(content)
                    
                    if task_data.get("status") == "pending":
                        next_retry = datetime.fromisoformat(task_data.get("next_retry", datetime.utcnow().isoformat()))
                        if datetime.utcnow() >= next_retry:
                            tasks.append(task_data)
            except Exception as e:
                logger.error(f"Error reading task file {task_file}: {e}")
                continue
        
        return tasks
    
    @staticmethod
    async def mark_completed(task_id: str):
        task_file = StorageConfig.RETRY_QUEUE / f"{task_id}.json"
        if task_file.exists():
            try:
                async with aiofiles.open(task_file, 'r') as f:
                    task_data = json.loads(await f.read())
                
                task_data["status"] = "completed"
                task_data["completed_at"] = datetime.utcnow().isoformat()
                
                async with aiofiles.open(task_file, 'w') as f:
                    await f.write(json.dumps(task_data, indent=2))
                
                logger.info(f"Task {task_id} marked as completed")
            except Exception as e:
                logger.error(f"Error marking task {task_id} as completed: {e}")
    
    @staticmethod
    async def increment_retry(task_id: str) -> bool:
        task_file = StorageConfig.RETRY_QUEUE / f"{task_id}.json"
        if not task_file.exists():
            return False
        
        try:
            async with aiofiles.open(task_file, 'r') as f:
                task_data = json.loads(await f.read())
            
            task_data["retry_count"] += 1
            task_data["last_retry"] = datetime.utcnow().isoformat()
            
            retry_count = task_data["retry_count"]
            created_at = datetime.fromisoformat(task_data["created_at"])
            now = datetime.utcnow()
            
            if retry_count <= 3:
                if now - created_at <= timedelta(minutes=15):
                    task_data["next_retry"] = (now + timedelta(minutes=5)).isoformat()
                else:
                    task_data["next_retry"] = (now + timedelta(hours=1)).isoformat()
            elif retry_count <= 5:
                task_data["next_retry"] = (now + timedelta(hours=1)).isoformat()
            else:
                task_data["status"] = "failed"
                logger.warning(f"Task {task_id} marked as failed after {retry_count} retries")
            
            async with aiofiles.open(task_file, 'w') as f:
                await f.write(json.dumps(task_data, indent=2))
            
            return task_data["status"] != "failed"
        except Exception as e:
            logger.error(f"Error incrementing retry for task {task_id}: {e}")
            return False
