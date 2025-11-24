from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.model.InferenceModelType import InferenceModelType

class IInferenceModelTypeRepo(ABC):
    @abstractmethod
    async def list_all(self) -> List[InferenceModelType]:pass

    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[InferenceModelType]:pass
