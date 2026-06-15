from pydantic import BaseModel
from typing import Optional

class LabTestCreate(BaseModel):
    patient_id: int
    doctor_id: int
    test_name: str
    status: str = "Requested"
    result: Optional[str] = None
    technician_notes: Optional[str] = None

class LabTestResponse(LabTestCreate):
    id: int
    class Config:
        from_attributes = True
