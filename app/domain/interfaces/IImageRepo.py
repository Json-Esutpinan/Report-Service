from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.model.Image import Image

class IImageRepo(ABC):
    @abstractmethod
    async def create(self, image: Image) -> Image:pass

    @abstractmethod
    async def list_by_report(self, report_id: int) -> List[Image]:pass

    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[Image]:pass
