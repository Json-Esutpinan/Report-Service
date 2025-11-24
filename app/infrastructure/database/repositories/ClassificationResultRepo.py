from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional

from app.domain.interfaces import IClassificationResultRepo
from app.domain.model.ClassificationResult import ClassificationResult as DomainClassificationResult
from app.infrastructure.database.orm.classification_result_orm import ClassificationResult as ORMClassificationResult

class ClassificationResultRepository(IClassificationResultRepo):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, result: DomainClassificationResult) -> DomainClassificationResult:
        orm = ORMClassificationResult(
            confidence=result.confidence,
            inference_model_id=result.inference_model_id,
            label_model_id=result.label_model_id,
            image_id=result.image_id,
        )
        self.session.add(orm)
        await self.session.commit()
        await self.session.refresh(orm)
        return DomainClassificationResult.model_validate(orm)

    async def list_by_image(self, image_id: int) -> List[DomainClassificationResult]:
        q = select(ORMClassificationResult).where(ORMClassificationResult.image_id == image_id)
        res = await self.session.execute(q)
        rows = res.scalars().all()
        return [DomainClassificationResult.model_validate(r) for r in rows]

    async def get_by_id(self, id: int) -> Optional[DomainClassificationResult]:
        q = select(ORMClassificationResult).where(ORMClassificationResult.idclassification_result == id)
        res = await self.session.execute(q)
        row = res.scalar_one_or_none()
        return DomainClassificationResult.model_validate(row) if row else None
