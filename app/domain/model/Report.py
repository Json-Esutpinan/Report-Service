from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.domain.model.Image import Image 

class Report(BaseModel):
    id_report: Optional[int] = None
    incident_type_id: int
    user_id: int
    created_at: datetime
    lat_lon: str # O un tipo 'Point' más específico si lo defines
    description: Optional[str]
    incident_status_id: int
    images: List[Image] = []
    
    model_config = {
        "from_attributes": True
    }