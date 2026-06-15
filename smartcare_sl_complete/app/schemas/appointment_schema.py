from pydantic import BaseModel
from typing import Optional

class AppointmentCreate(BaseModel):
    patient_id: int
    doctor_id: int
    service_id: Optional[int] = None
    appointment_date: str
    appointment_time: str
    reason: Optional[str] = None
    priority: str = "Normal"

class AppointmentResponse(AppointmentCreate):
    id: int
    appointment_number: Optional[str] = None
    queue_number: Optional[str] = None
    status: str
    class Config:
        from_attributes = True
