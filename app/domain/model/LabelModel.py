from pydantic import BaseModel

class LabelModel(BaseModel):
    idlabel_model: int
    label_name: str

    model_config = {"from_attributes": True}