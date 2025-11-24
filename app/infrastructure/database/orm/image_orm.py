from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.infrastructure.database.orm.base import Base

class Image(Base):
    __tablename__ = 'image'
    idimage = Column(Integer, primary_key=True)
    image_path = Column(String(500))
    report_id = Column(Integer, ForeignKey('report.id_report'))
    report = relationship("Report", back_populates="images")
    classification_results = relationship("ClassificationResult", back_populates="image")