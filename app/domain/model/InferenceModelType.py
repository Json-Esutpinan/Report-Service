from pydantic import BaseModel
from typing import Optional

class InferenceModelType(BaseModel):
    idinference_model_type: int
    name: str
    description: Optional[str]

    model_config = {"from_attributes": True}