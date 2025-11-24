from pydantic import BaseModel
from typing import Optional

class IncidentType(BaseModel):
    id_incident: int
    name: str
    description: Optional[str]

    model_config = {"from_attributes": True}