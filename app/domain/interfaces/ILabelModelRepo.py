from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.model.LabelModel import LabelModel

class ILabelModelRepo(ABC):
    @abstractmethod
    async def list_all(self) -> List[LabelModel]:pass

    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[LabelModel]:pass
