from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.infrastructure.database.orm.base import Base


class LabelModel(Base):
    __tablename__ = 'label_model'

    idlabel_model = Column(Integer, primary_key=True)
    label_name = Column(String(45), nullable=False)

    classification_results = relationship("ClassificationResult", back_populates="label_model")
