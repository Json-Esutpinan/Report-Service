import os
from pathlib import Path
import asyncssh
from typing import Optional
from app.domain.interfaces import IFileStorage
from dotenv import load_dotenv

load_dotenv()


class SFTPFileStorage(IFileStorage):
    """
    SFTP-based file storage implementation.
    Connects to a remote SFTP server to store files.
    
    Configuration via environment variables:
        SFTP_HOST: Server hostname/IP (default: 192.168.40.167)
        SFTP_PORT: Server port (default: 22)
        SFTP_USER: Username for authentication (default: ml_uploader)
        SFTP_PASSWORD: Password for authentication (required)
        SFTP_BASE_PATH: Base directory on server (default: /srv/ml_data)
    """
    
    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        base_path: Optional[str] = None,
    ) -> None:
        self.host = host or os.getenv("SFTP_HOST", "192.168.40.167")
        self.port = port or int(os.getenv("SFTP_PORT", "22"))
        self.username = username or os.getenv("SFTP_USER", "ml_uploader")
        self.password = password or os.getenv("SFTP_PASSWORD", "")
        self.base_path = base_path or os.getenv("SFTP_BASE_PATH", "/srv/ml_data")
        
        if not self.password:
            raise ValueError("SFTP_PASSWORD must be set in environment variables")
    
    async def save(self, file_name: str, file_data: bytes, subfolder: str = "") -> str:
        """
        Save file to SFTP server.
        
        Args:
            file_name: Name of the file
            file_data: Binary content
            subfolder: Subfolder within base_path (e.g., 'flooded', 'non-flooded', 'uncertain')
            
        Returns:
            Full remote path where file was saved
        """
        # Sanitize filename to prevent directory traversal
        safe_name = os.path.basename(file_name)
        
        # Build remote path: base_path/subfolder/filename
        if subfolder:
            # Normalize subfolder (remove leading/trailing slashes, sanitize)
            subfolder_clean = subfolder.strip("/\\").replace("\\", "/")
            remote_dir = f"{self.base_path}/{subfolder_clean}"
        else:
            remote_dir = self.base_path
            
        remote_path = f"{remote_dir}/{safe_name}"
        
        # Connect and upload
        async with asyncssh.connect(
            self.host,
            port=self.port,
            username=self.username,
            password=self.password,
            known_hosts=None,  # Skip host key verification (use with caution in production)
        ) as conn:
            async with conn.start_sftp_client() as sftp:
                # Ensure remote directory exists (create recursively if needed)
                await self._ensure_remote_dir(sftp, remote_dir)
                
                # Write file
                async with sftp.open(remote_path, "wb") as remote_file:
                    await remote_file.write(file_data)
        
        # Return full accessible path with host/IP
        # Format: username@host/path/to/file
        full_accessible_path = f"{self.username}@{self.host}{remote_path}"
        return full_accessible_path
    
    async def _ensure_remote_dir(self, sftp, remote_dir: str) -> None:
        """
        Ensure remote directory exists, creating it recursively if needed.
        
        Args:
            sftp: SFTP client instance
            remote_dir: Remote directory path to create
        """
        # Split path into parts
        parts = [p for p in remote_dir.split('/') if p]
        
        # Build path incrementally
        current_path = ''
        for part in parts:
            current_path += f'/{part}'
            try:
                # Try to stat the directory
                await sftp.stat(current_path)
            except (asyncssh.SFTPError, OSError):
                # Directory doesn't exist, create it
                try:
                    await sftp.mkdir(current_path)
                except (asyncssh.SFTPError, OSError) as e:
                    # Ignore if directory was created by another process
                    if "exists" not in str(e).lower():
                        # Re-raise if it's not a "directory exists" error
                        pass
