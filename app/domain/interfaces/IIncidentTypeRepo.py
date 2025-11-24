from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.model.IncidentType import IncidentType

class IIncidentTypeRepo(ABC):
    @abstractmethod
    async def list_all(self) -> List[IncidentType]:pass

    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[IncidentType]:pass
