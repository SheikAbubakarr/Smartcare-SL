from sqlalchemy import Column, Integer, String, Text, Float, Boolean
from app.database import Base


class ClinicService(Base):
    __tablename__ = "clinic_services"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    description = Column(Text, nullable=True)
    price = Column(Float, default=0)
    duration_minutes = Column(Integer, default=30)
    is_available = Column(Boolean, default=True)
