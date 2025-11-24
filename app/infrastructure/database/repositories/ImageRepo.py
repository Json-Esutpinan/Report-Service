from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional

from app.domain.interfaces import IImageRepo
from app.domain.model.Image import Image as DomainImage
from app.infrastructure.database.orm.image_orm import Image as ORMImage

class ImageRepository(IImageRepo):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, image: DomainImage) -> DomainImage:
        orm = ORMImage(
            image_path=image.image_path,
            report_id=image.report_id,
        )
        self.session.add(orm)
        await self.session.commit()
        await self.session.refresh(orm)
        return DomainImage.model_validate(orm)

    async def list_by_report(self, report_id: int) -> List[DomainImage]:
        q = select(ORMImage).where(ORMImage.report_id == report_id)
        res = await self.session.execute(q)
        rows = res.scalars().all()
        return [DomainImage.model_validate(r) for r in rows]

    async def get_by_id(self, id: int) -> Optional[DomainImage]:
        q = select(ORMImage).where(ORMImage.idimage == id)
        res = await self.session.execute(q)
        row = res.scalar_one_or_none()
        return DomainImage.model_validate(row) if row else None
