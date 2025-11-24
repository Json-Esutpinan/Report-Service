from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional

from app.domain.interfaces import IIncidentTypeRepo
from app.domain.model.IncidentType import IncidentType as DomainIncidentType
from app.infrastructure.database.orm.incident_type_orm import IncidentType as ORMIncidentType

class IncidentTypeRepository(IIncidentTypeRepo):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_all(self) -> List[DomainIncidentType]:
        q = select(ORMIncidentType)
        res = await self.session.execute(q)
        rows = res.scalars().all()
        return [DomainIncidentType.model_validate(r) for r in rows]

    async def get_by_id(self, id: int) -> Optional[DomainIncidentType]:
        q = select(ORMIncidentType).where(ORMIncidentType.id_incident == id)
        res = await self.session.execute(q)
        row = res.scalar_one_or_none()
        return DomainIncidentType.model_validate(row) if row else None
