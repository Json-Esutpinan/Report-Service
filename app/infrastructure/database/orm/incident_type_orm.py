from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.infrastructure.database.orm.base import Base

class IncidentType(Base):
    __tablename__ = 'incident_type'

    id_incident = Column(Integer, primary_key=True)
    name = Column(String(45), nullable=False)
    description = Column(String(45))

    reports = relationship("Report", back_populates="incident_type")
