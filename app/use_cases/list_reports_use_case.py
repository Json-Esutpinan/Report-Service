from typing import List, Dict, Any
from sqlalchemy import select
from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.database.orm.report_orm import Report as ORMReport
from app.infrastructure.database.orm.image_orm import Image as ORMImage
from app.infrastructure.database.orm.classification_result_orm import ClassificationResult as ORMClassificationResult
from app.infrastructure.database.orm.label_model_orm import LabelModel as ORMLabelModel
from geoalchemy2.functions import ST_X, ST_Y
from sqlalchemy.orm import selectinload

colombia_tz= timezone(offset=-timedelta(hours=5))

class ListReportsUseCase:
    """
    Returns a list of report summaries including: confidence (max per report), date, location, description.
    """
    def __init__(self, session: AsyncSession) -> None:
        
        self.session = session

    async def execute(self) -> List[Dict[str, Any]]:
        """Return summaries for reports created in the last 24 hours that contain flooded or uncertain images.
        Optimized with a single JOIN query to reduce round trips."""
        from sqlalchemy import func, and_
        
        cutoff = datetime.now(colombia_tz) - timedelta(hours=24)

        query = (
            select(
                ORMReport.id_report,
                ORMReport.created_at,
                ST_Y(ORMReport.lat_lon).label("lat"),
                ST_X(ORMReport.lat_lon).label("lon"),
                func.max(ORMClassificationResult.confidence).label("max_confidence"),
                func.max(ORMLabelModel.label_name).label("primary_label")
            )
            .join(ORMImage, ORMReport.id_report == ORMImage.report_id)
            .join(ORMClassificationResult, ORMImage.idimage == ORMClassificationResult.image_id)
            .join(ORMLabelModel, ORMClassificationResult.label_model_id == ORMLabelModel.idlabel_model)
            .where(
                and_(
                    ORMReport.created_at >= cutoff,
                    func.lower(ORMLabelModel.label_name).in_(['flooded', 'uncertain'])
                )
            )
            .group_by(
                ORMReport.id_report,
                ORMReport.created_at,
                ORMReport.lat_lon
            )
        )
        
        result = await self.session.execute(query)
        rows = result.all()
        
        summaries: List[Dict[str, Any]] = []
        for row in rows:
            summaries.append({
                "id_report": row.id_report,
                "confidence": float(row.max_confidence) if row.max_confidence is not None else None,
                "created_at": row.created_at,
                "lat": float(row.lat) if row.lat is not None else None,
                "lon": float(row.lon) if row.lon is not None else None,
                "label": row.primary_label  # Label for display/coloring
            })
        
        return summaries
