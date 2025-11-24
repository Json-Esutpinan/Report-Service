from abc import ABC, abstractmethod

class IFileStorage(ABC):
    @abstractmethod
    async def save(self, file_name: str, file_data: bytes, subfolder: str = "") -> str:
        """
        Save file to storage.
        
        Args:
            file_name: Name of the file to save
            file_data: Binary content of the file
            subfolder: Optional subfolder path (e.g., 'flooded', 'non-flooded', 'uncertain')
            
        Returns:
            str: Full path where the file was saved
        """
        pass