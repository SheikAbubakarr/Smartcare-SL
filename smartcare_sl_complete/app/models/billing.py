from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.sql import func
from app.database import Base


class Bill(Base):
    __tablename__ = "bills"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    service_fee = Column(Float, default=0)
    lab_fee = Column(Float, default=0)
    medicine_fee = Column(Float, default=0)
    total_amount = Column(Float, default=0)
    payment_method = Column(String, nullable=True)
    payment_status = Column(String, default="Unpaid")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
