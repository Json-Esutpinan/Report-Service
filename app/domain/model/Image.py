from pydantic import BaseModel
from typing import Optional

class Image(BaseModel):
    idimage: Optional[int] = None
    image_path: str
    report_id: int
    # Added per-image classification metadata
    label: Optional[str] = None
    confidence: Optional[float] = None

    model_config = {
        "from_attributes": True
    }