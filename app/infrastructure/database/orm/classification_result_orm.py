from sqlalchemy import Column, Integer, ForeignKey, Float
from app.infrastructure.database.orm.base import Base
from sqlalchemy.orm import relationship

class ClassificationResult(Base):
    __tablename__ = 'classification_result'

    idclassification_result = Column(Integer, primary_key=True)
    confidence = Column(Float)
    inference_model_id = Column(Integer, ForeignKey('inference_model.idinference_model'))
    label_model_id = Column(Integer, ForeignKey('label_model.idlabel_model'))
    image_id = Column(Integer, ForeignKey('image.idimage'))

    inference_model = relationship("InferenceModel", back_populates="classification_results")
    label_model = relationship("LabelModel", back_populates="classification_results")
    image = relationship("Image", back_populates="classification_results")
