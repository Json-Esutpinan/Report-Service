from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.infrastructure.database.orm.base import Base

class InferenceModel(Base):
    __tablename__ = 'inference_model'

    idinference_model = Column(Integer, primary_key=True)
    model_name = Column(String(45), nullable=False)
    model_version = Column(String(45))
    inference_model_type_id = Column(Integer, ForeignKey('inference_model_type.idinference_model_type'))

    model_type = relationship("InferenceModelType", back_populates="models")
    classification_results = relationship("ClassificationResult", back_populates="inference_model")
