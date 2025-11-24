from abc import ABC, abstractmethod
from app.domain.model import Report
from typing import Optional

class IReportRepository(ABC):
    @abstractmethod
    async def create_report(self, report_data: Report) -> Report:pass
    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[Report]:pass