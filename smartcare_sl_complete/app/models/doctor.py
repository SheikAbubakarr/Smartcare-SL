from sqlalchemy import Column, Integer, String, Boolean, Float, DateTime
from sqlalchemy.sql import func
from app.database import Base


class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    specialization = Column(String, nullable=False)
    qualification = Column(String, nullable=True)
    license_number = Column(String, unique=True, nullable=True)
    phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    available_days = Column(String, nullable=True)
    consultation_fee = Column(Float, default=0)
    is_available = Column(Boolean, default=True)
    photo_url = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
