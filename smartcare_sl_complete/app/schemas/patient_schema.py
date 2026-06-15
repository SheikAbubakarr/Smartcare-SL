from pydantic import BaseModel
from typing import Optional

class PatientCreate(BaseModel):
    full_name: str
    gender: str
    date_of_birth: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    blood_group: Optional[str] = None
    allergies: Optional[str] = None
    chronic_diseases: Optional[str] = None
    emergency_contact: Optional[str] = None

class PatientResponse(PatientCreate):
    id: int
    patient_number: Optional[str] = None
    class Config:
        from_attributes = True
