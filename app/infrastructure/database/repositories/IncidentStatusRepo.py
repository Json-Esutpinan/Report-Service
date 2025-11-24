from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional

from app.domain.interfaces import IIncidentStatusRepo
from app.domain.model.IncidentStatus import IncidentStatus as DomainIncidentStatus
from app.infrastructure.database.orm.incident_status_orm import IncidentStatus as ORMIncidentStatus

class IncidentStatusRepository(IIncidentStatusRepo):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_all(self) -> List[DomainIncidentStatus]:
        q = select(ORMIncidentStatus)
        res = await self.session.execute(q)
        rows = res.scalars().all()
        return [DomainIncidentStatus.model_validate(r) for r in rows]

    async def get_by_id(self, id: int) -> Optional[DomainIncidentStatus]:
        q = select(ORMIncidentStatus).where(ORMIncidentStatus.idincident_status == id)
        res = await self.session.execute(q)
        row = res.scalar_one_or_none()
        return DomainIncidentStatus.model_validate(row) if row else None
