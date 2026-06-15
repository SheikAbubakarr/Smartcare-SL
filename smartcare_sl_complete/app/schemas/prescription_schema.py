from pydantic import BaseModel
from typing import Optional

class PrescriptionCreate(BaseModel):
    medical_record_id: int
    medicine_name: str
    dosage: str
    frequency: str
    duration: str
    instructions: Optional[str] = None

class PrescriptionResponse(PrescriptionCreate):
    id: int
    class Config:
        from_attributes = True
