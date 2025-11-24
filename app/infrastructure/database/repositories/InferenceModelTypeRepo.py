from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional

from app.domain.interfaces import IInferenceModelTypeRepo
from app.domain.model.InferenceModelType import InferenceModelType as DomainInferenceModelType
from app.infrastructure.database.orm.inference_model_type_orm import InferenceModelType as ORMInferenceModelType

class InferenceModelTypeRepository(IInferenceModelTypeRepo):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_all(self) -> List[DomainInferenceModelType]:
        q = select(ORMInferenceModelType)
        res = await self.session.execute(q)
        rows = res.scalars().all()
        return [DomainInferenceModelType.model_validate(r) for r in rows]

    async def get_by_id(self, id: int) -> Optional[DomainInferenceModelType]:
        q = select(ORMInferenceModelType).where(ORMInferenceModelType.idinference_model_type == id)
        res = await self.session.execute(q)
        row = res.scalar_one_or_none()
        return DomainInferenceModelType.model_validate(row) if row else None
