from sqlalchemy import Column, Integer, String, BigInteger
from sqlalchemy.orm import relationship
from app.infrastructure.database.orm.base import Base

class TelegramUser(Base):
    __tablename__ = 'telegram_user'
    id_user = Column(Integer, primary_key=True)
    user_name = Column(String(100))
    chat_id = Column(BigInteger)
    
    reports = relationship("Report", back_populates="user")