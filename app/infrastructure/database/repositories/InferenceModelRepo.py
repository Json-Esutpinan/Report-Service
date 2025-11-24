from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional

from app.domain.interfaces import IInferenceModelRepo
from app.domain.model.InferenceModel import InferenceModel as DomainInferenceModel
from app.infrastructure.database.orm.inference_model_orm import InferenceModel as ORMInferenceModel

class InferenceModelRepository(IInferenceModelRepo):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_all(self) -> List[DomainInferenceModel]:
        q = select(ORMInferenceModel)
        res = await self.session.execute(q)
        rows = res.scalars().all()
        return [DomainInferenceModel.model_validate(r) for r in rows]

    async def get_by_id(self, id: int) -> Optional[DomainInferenceModel]:
        q = select(ORMInferenceModel).where(ORMInferenceModel.idinference_model == id)
        res = await self.session.execute(q)
        row = res.scalar_one_or_none()
        return DomainInferenceModel.model_validate(row) if row else None

    async def create(self, model: DomainInferenceModel) -> DomainInferenceModel:
        orm = ORMInferenceModel(
            model_name=model.model_name,
            model_version=model.model_version,
            inference_model_type_id=model.inference_model_type_id,
        )
        self.session.add(orm)
        await self.session.commit()
        await self.session.refresh(orm)
        return DomainInferenceModel.model_validate(orm)
