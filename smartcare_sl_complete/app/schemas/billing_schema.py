from pydantic import BaseModel
from typing import Optional

class BillCreate(BaseModel):
    patient_id: int
    service_fee: float = 0
    lab_fee: float = 0
    medicine_fee: float = 0
    payment_method: Optional[str] = None
    payment_status: str = "Unpaid"

class BillResponse(BillCreate):
    id: int
    total_amount: float
    class Config:
        from_attributes = True
