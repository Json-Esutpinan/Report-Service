from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from geoalchemy2.functions import ST_AsText
from app.domain.interfaces import IReportRepository
from app.domain.model.Report import Report as DomainReport
from app.domain.model.Image import Image as DomainImage
from app.infrastructure.database.orm.report_orm import Report as ORMReport
from app.infrastructure.database.orm.image_orm import Image as ORMImage
from typing import List, Optional

class ReportRepository(IReportRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_report(self, report_data: DomainReport) -> DomainReport:
        
        image_paths = [img.image_path for img in report_data.images]
        
        orm_report = ORMReport(
            incident_type_id=report_data.incident_type_id,
            user_id=report_data.user_id,
            created_at=report_data.created_at,
            lat_lon=report_data.lat_lon,
            description=report_data.description,
            incident_status_id=report_data.incident_status_id
        )

        self.session.add(orm_report)
        await self.session.flush()        
        
        orm_images = []
        for path in image_paths:
            orm_images.append(ORMImage(image_path=path, report_id=orm_report.id_report))
        
        self.session.add_all(orm_images)
        await self.session.commit()
        await self.session.refresh(orm_report)

        # Convert ORM to Domain model manually to handle geometry and eager-loaded images
        return self._orm_to_domain(orm_report, orm_images)

    async def get_by_id(self, id: int) -> Optional[DomainReport]:
        """
        Retrieve a report by its ID.
        
        Args:
            id: Report ID (id_report)
            
        Returns:
            DomainReport if found, None otherwise
        """
        stmt = select(ORMReport).options(selectinload(ORMReport.images)).where(ORMReport.id_report == id)
        result = await self.session.execute(stmt)
        orm_report = result.scalar_one_or_none()
        
        if orm_report is None:
            return None
        
        # Eager load images if not already loaded
        images = orm_report.images if orm_report.images else []
        return self._orm_to_domain(orm_report, images)
    
    def _orm_to_domain(self, orm_report: ORMReport, orm_images: List[ORMImage]) -> DomainReport:
        """
        Convert ORM Report to Domain Report, handling geometry conversion.
        
        Args:
            orm_report: SQLAlchemy ORM Report instance
            orm_images: List of SQLAlchemy ORM Image instances
            
        Returns:
            Domain Report model
        """
        # Convert WKBElement geometry to WKT string
        lat_lon_wkt = str(orm_report.lat_lon) if orm_report.lat_lon else "POINT(0 0)"
        
        # Convert ORM images to domain images
        domain_images = [
            DomainImage(
                idimage=img.idimage,
                image_path=img.image_path,
                report_id=img.report_id
            )
            for img in orm_images
        ]
        
        return DomainReport(
            id_report=orm_report.id_report,
            incident_type_id=orm_report.incident_type_id,
            user_id=orm_report.user_id,
            created_at=orm_report.created_at,
            lat_lon=lat_lon_wkt,
            description=orm_report.description,
            incident_status_id=orm_report.incident_status_id,
            images=domain_images
        )