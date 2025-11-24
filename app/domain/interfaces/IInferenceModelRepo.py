from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.model.InferenceModel import InferenceModel

class IInferenceModelRepo(ABC):
    @abstractmethod
    async def list_all(self) -> List[InferenceModel]:pass

    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[InferenceModel]:pass

    @abstractmethod
    async def create(self, model: InferenceModel) -> InferenceModel:pass
