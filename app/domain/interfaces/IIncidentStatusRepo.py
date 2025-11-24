from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.model.IncidentStatus import IncidentStatus

class IIncidentStatusRepo(ABC):
    @abstractmethod
    async def list_all(self) -> List[IncidentStatus]:pass

    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[IncidentStatus]:pass
