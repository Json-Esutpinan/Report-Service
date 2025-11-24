from pydantic import BaseModel
from typing import Optional

class IncidentStatus(BaseModel):
    idincident_status: int
    status_name: str
    description: Optional[str]

    model_config = {"from_attributes": True}