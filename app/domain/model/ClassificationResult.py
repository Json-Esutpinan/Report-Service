from pydantic import BaseModel

class ClassificationResult(BaseModel):
    idclassification_result: int
    confidence: float
    inference_model_id: int
    label_model_id: int
    image_id: int

    model_config = {"from_attributes": True}