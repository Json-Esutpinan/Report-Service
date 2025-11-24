from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional

from app.domain.interfaces import ILabelModelRepo
from app.domain.model.LabelModel import LabelModel as DomainLabelModel
from app.infrastructure.database.orm.label_model_orm import LabelModel as ORMLabelModel

class LabelModelRepository(ILabelModelRepo):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_all(self) -> List[DomainLabelModel]:
        q = select(ORMLabelModel)
        res = await self.session.execute(q)
        rows = res.scalars().all()
        return [DomainLabelModel.model_validate(r) for r in rows]

    async def get_by_id(self, id: int) -> Optional[DomainLabelModel]:
        q = select(ORMLabelModel).where(ORMLabelModel.idlabel_model == id)
        res = await self.session.execute(q)
        row = res.scalar_one_or_none()
        return DomainLabelModel.model_validate(row) if row else None

    async def get_by_name(self, name: str) -> Optional[DomainLabelModel]:
        q = select(ORMLabelModel).where(ORMLabelModel.label_name == name)
        res = await self.session.execute(q)
        row = res.scalar_one_or_none()
        return DomainLabelModel.model_validate(row) if row else None

    async def create(self, label_name: str) -> DomainLabelModel:
        orm = ORMLabelModel(label_name=label_name)
        self.session.add(orm)
        await self.session.commit()
        await self.session.refresh(orm)
        return DomainLabelModel.model_validate(orm)
