from pydantic import BaseModel
from typing import Optional

class EmergencyCreate(BaseModel):
    patient_id: int
    emergency_type: str
    severity: str = "High"
    description: Optional[str] = None
    status: str = "Open"

class EmergencyResponse(EmergencyCreate):
    id: int
    class Config:
        from_attributes = True
