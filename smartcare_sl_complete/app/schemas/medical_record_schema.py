from pydantic import BaseModel
from typing import Optional

class MedicalRecordCreate(BaseModel):
    patient_id: int
    doctor_id: int
    symptoms: Optional[str] = None
    diagnosis: str
    treatment: Optional[str] = None
    notes: Optional[str] = None

class MedicalRecordResponse(MedicalRecordCreate):
    id: int
    class Config:
        from_attributes = True
