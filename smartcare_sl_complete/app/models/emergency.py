from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.sql import func
from app.database import Base


class EmergencyCase(Base):
    __tablename__ = "emergency_cases"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    emergency_type = Column(String, nullable=False)
    severity = Column(String, default="High")
    description = Column(Text, nullable=True)
    status = Column(String, default="Open")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
