import asyncio
from datetime import datetime, timedelta
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import aiofiles

from app.infrastructure.database.orm.image_orm import Image as ORMImage
from app.infrastructure.storage.sftp_file_storage import SFTPFileStorage
from app.infrastructure.queue.retry_queue import RetryQueue
from app.config.storage_config import StorageConfig
from app.config.dependencies import get_session
from app.config.logger import get_logger

logger = get_logger(__name__)

class SyncWorker:
    def __init__(self, interval_seconds: int = 30):
        self.interval = interval_seconds
        self.running = False
        self.sftp_storage = None
    
    async def start(self):
        self.running = True
        logger.info("SyncWorker started")
        
        while self.running:
            try:
                await self._sync_temp_images()
                await self._process_retry_queue()
                await self._cleanup_orphaned_files()
            except Exception as e:
                logger.error(f"Error in sync worker: {e}")
            
            await asyncio.sleep(self.interval)
    
    def stop(self):
        self.running = False
        logger.info("SyncWorker stopped")
    
    async def _ensure_sftp(self):
        if self.sftp_storage is None:
            try:
                self.sftp_storage = SFTPFileStorage()
            except Exception as e:
                logger.error(f"SFTP initialization failed: {e}")
                return False
        return True
    
    async def _sync_temp_images(self):
        if not await self._ensure_sftp():
            return
        # Short-circuit if there are no files under temp_storage/images/temp
        temp_root = StorageConfig.TEMP_IMAGES / "temp"
        try:
            if not temp_root.exists() or not any(p.is_file() for p in temp_root.rglob("*")):
                logger.debug("No files under temp storage; skipping sync cycle")
                return
        except Exception:
            # If traversal fails, continue with DB-driven check
            pass
        
        async for session in get_session():
            try:
                result = await session.execute(
                    select(ORMImage).where(ORMImage.image_path.like("temp/%"))
                )
                temp_images = result.scalars().all()
                
                if not temp_images:
                    return
                
                logger.info(f"Found {len(temp_images)} images in temp storage")
                
                for image_orm in temp_images:
                    try:
                        # Avoid calling migrate if corresponding local file does not exist
                        local_path = self._get_local_temp_path(image_orm.image_path)
                        if not local_path.exists():
                            logger.debug(f"Skip migrate; local temp file missing: {local_path}")
                            continue
                        await self._migrate_image(session, image_orm)
                    except Exception as e:
                        logger.error(f"Failed to migrate image {image_orm.idimage}: {e}")
                        await RetryQueue.enqueue_task(
                            image_id=image_orm.idimage,
                            temp_path=image_orm.image_path,
                            report_id=image_orm.report_id
                        )
                
            except Exception as e:
                logger.error(f"Error in sync_temp_images: {e}")
            break
    
    async def _migrate_image(self, session: AsyncSession, image_orm: ORMImage):
        temp_path_parts = image_orm.image_path.split("/")
        if len(temp_path_parts) < 2:
            return
        
        subfolder = temp_path_parts[1] if len(temp_path_parts) > 2 else ""
        filename = temp_path_parts[-1]
        
        # Files saved locally by StorageAdapter fallback land in: TEMP_IMAGES / "temp" / <subfolder?> / filename
        full_temp_path = StorageConfig.TEMP_IMAGES / "temp"
        if subfolder:
            full_temp_path = full_temp_path / subfolder
        full_temp_path = full_temp_path / filename
        if not full_temp_path.exists():
            logger.warning(f"Temp file not found: {full_temp_path}")
            return
        
        async with aiofiles.open(full_temp_path, 'rb') as f:
            content = await f.read()
        
        primary_path = await self.sftp_storage.save(filename, content, subfolder=subfolder)
        
        image_orm.image_path = primary_path
        await session.commit()
        
        full_temp_path.unlink()
        logger.info(f"Migrated image {image_orm.idimage}: {image_orm.image_path}")
    
    async def _process_retry_queue(self):
        if not await self._ensure_sftp():
            return
        
        tasks = await RetryQueue.get_pending_tasks()
        
        if not tasks:
            return
        
        logger.info(f"Processing {len(tasks)} retry tasks")
        
        async for session in get_session():
            for task in tasks:
                try:
                    result = await session.execute(
                        select(ORMImage).where(ORMImage.idimage == task["image_id"])
                    )
                    image_orm = result.scalar_one_or_none()
                    
                    if image_orm and image_orm.image_path.startswith("temp/"):
                        # Skip if local file for this record no longer exists
                        local_path = self._get_local_temp_path(image_orm.image_path)
                        if not local_path.exists():
                            await RetryQueue.mark_completed(task["task_id"])
                            continue
                        await self._migrate_image(session, image_orm)
                        await RetryQueue.mark_completed(task["task_id"])
                    else:
                        await RetryQueue.mark_completed(task["task_id"])
                        
                except Exception as e:
                    logger.error(f"Failed to process task {task['task_id']}: {e}")
                    await RetryQueue.increment_retry(task["task_id"])
            break
    
    async def _cleanup_orphaned_files(self):
        cutoff_date = datetime.utcnow() - timedelta(days=StorageConfig.CLEANUP_DAYS)
        
        temp_images_dir = StorageConfig.TEMP_IMAGES
        if not temp_images_dir.exists():
            return
        
        async for session in get_session():
            try:
                for file_path in temp_images_dir.rglob("*"):
                    if not file_path.is_file():
                        continue
                    
                    file_mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                    if file_mtime > cutoff_date:
                        continue
                    
                    # Build the DB-style relative path: 'temp/<subfolder?>/<filename>'
                    try:
                        relative_db_path = str(file_path.relative_to(StorageConfig.TEMP_IMAGES)).replace('\\','/')
                    except Exception:
                        # Fallback: best-effort normalization
                        relative_db_path = file_path.as_posix()
                    
                    result = await session.execute(
                        select(ORMImage).where(ORMImage.image_path == relative_db_path)
                    )
                    image_exists = result.scalar_one_or_none()
                    
                    if not image_exists:
                        file_path.unlink()
                        logger.info(f"Cleaned orphaned file: {file_path}")
                
            except Exception as e:
                logger.error(f"Error in cleanup_orphaned_files: {e}")
            break

    def _get_local_temp_path(self, db_image_path: str) -> Path:
        """
        Translate a DB temp path like 'temp/<subfolder?>/<filename>' into the
        actual local filesystem path under TEMP_IMAGES.
        """
        parts = [p for p in db_image_path.split('/') if p]
        # Expect patterns: ['temp', filename] or ['temp', subfolder, filename]
        if not parts or parts[0] != 'temp':
            return StorageConfig.TEMP_IMAGES / "nonexistent"
        if len(parts) == 2:
            return StorageConfig.TEMP_IMAGES / 'temp' / parts[1]
        # len >= 3
        return StorageConfig.TEMP_IMAGES / 'temp' / parts[1] / parts[-1]
