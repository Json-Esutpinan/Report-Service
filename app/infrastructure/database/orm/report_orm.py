from sqlalchemy import Column, Integer, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from app.infrastructure.database.orm.base import Base

class Report(Base):
    __tablename__ = 'report'
    id_report = Column(Integer, primary_key=True)
    incident_type_id = Column(Integer, ForeignKey('incident_type.id_incident'))
    user_id = Column(Integer, ForeignKey('telegram_user.id_user'))
    created_at = Column(DateTime)
    lat_lon = Column(Geometry(geometry_type='POINT'))
    modified_timestamp = Column(DateTime)
    description = Column(Text)
    incident_status_id = Column(Integer, ForeignKey('incident_status.idincident_status'))

    images = relationship("Image", back_populates="report")
    user = relationship("TelegramUser", back_populates="reports")
    incident_type = relationship("IncidentType", back_populates="reports")
    incident_status = relationship("IncidentStatus", back_populates="reports")
