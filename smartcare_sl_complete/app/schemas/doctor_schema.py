from pydantic import BaseModel
from typing import Optional

class DoctorCreate(BaseModel):
    full_name: str
    specialization: str
    qualification: Optional[str] = None
    license_number: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    available_days: Optional[str] = None
    consultation_fee: float = 0
    is_available: bool = True

class DoctorResponse(DoctorCreate):
    id: int
    class Config:
        from_attributes = True
