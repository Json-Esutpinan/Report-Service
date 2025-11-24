import os
from pathlib import Path
from app.domain.interfaces import IFileStorage
from dotenv import load_dotenv

load_dotenv()

class LocalFileStorage(IFileStorage):
    def __init__(self, base_dir: str | None = None) -> None:
        base_dir = base_dir or os.getenv("UPLOAD_DIR", "uploads")
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    async def save(self, file_name: str, file_data: bytes, subfolder: str = "") -> str:
        safe_name = os.path.basename(file_name)
        
        # Build target directory with subfolder if provided
        if subfolder:
            subfolder_clean = subfolder.strip("/\\").replace("\\", "/")
            target_dir = self.base_dir / subfolder_clean
            target_dir.mkdir(parents=True, exist_ok=True)
        else:
            target_dir = self.base_dir
            
        target_path = target_dir / safe_name
        # Overwrite if exists
        async with await self._write_bytes(target_path, file_data):
            pass
        return str(target_path)

    async def _write_bytes(self, path: Path, data: bytes):
        class _CM:
            def __init__(self, p: Path, d: bytes):
                self.p = p
                self.d = d
            async def __aenter__(self):
                self.p.write_bytes(self.d)
                return self
            async def __aexit__(self, exc_type, exc, tb):
                return False
        return _CM(path, data)
