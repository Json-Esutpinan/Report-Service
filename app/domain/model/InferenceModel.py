from pydantic import BaseModel
from typing import Optional

class InferenceModel(BaseModel):
    idinference_model: int
    model_name: str
    model_version: Optional[str]
    inference_model_type_id: int

    model_config = {"from_attributes": True}