import os
from pathlib import Path
from app.domain.interfaces.IFileStorage import IFileStorage
from app.infrastructure.storage.sftp_file_storage import SFTPFileStorage
from app.infrastructure.storage.local_file_storage import LocalFileStorage
from app.config.storage_config import StorageConfig
from app.config.logger import get_logger

logger = get_logger(__name__)

class StorageAdapter(IFileStorage):
    def __init__(self):
        try:
            self.primary = SFTPFileStorage()
            self.primary_available = True
        except Exception as e:
            logger.warning(f"SFTP unavailable: {e}")
            self.primary_available = False
        
        self.fallback = LocalFileStorage(base_dir=str(StorageConfig.TEMP_IMAGES))
    
    async def save(self, file_name: str, file_data: bytes, subfolder: str = "") -> str:
        if self.primary_available:
            try:
                path = await self.primary.save(file_name, file_data, subfolder)
                return path
            except Exception as e:
                logger.error(f"SFTP save failed: {e}")
                self.primary_available = False
        
        safe_name = os.path.basename(file_name)
        temp_subfolder = f"temp/{subfolder}" if subfolder else "temp"
        await self.fallback.save(safe_name, file_data, subfolder=temp_subfolder)
        
        return f"{temp_subfolder}/{safe_name}"
