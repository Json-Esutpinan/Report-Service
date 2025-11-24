from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.infrastructure.database.orm.base import Base

class InferenceModelType(Base):
    __tablename__ = 'inference_model_type'

    idinference_model_type = Column(Integer, primary_key=True)
    name = Column(String(45), nullable=False)
    description = Column(String(45))

    models = relationship("InferenceModel", back_populates="model_type")
