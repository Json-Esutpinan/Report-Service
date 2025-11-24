from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.infrastructure.database.orm.base import Base

class IncidentStatus(Base):
    __tablename__ = 'incident_status'

    idincident_status = Column(Integer, primary_key=True)
    status_name = Column(String(50), nullable=False)
    description = Column(String(45))

    reports = relationship("Report", back_populates="incident_status")
