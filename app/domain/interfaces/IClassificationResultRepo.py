from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.model.ClassificationResult import ClassificationResult

class IClassificationResultRepo(ABC):
    @abstractmethod
    async def create(self, result: ClassificationResult) -> ClassificationResult:pass

    @abstractmethod
    async def list_by_image(self, image_id: int) -> List[ClassificationResult]:pass

    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[ClassificationResult]:pass
