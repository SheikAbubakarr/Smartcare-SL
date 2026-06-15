from pydantic import BaseModel
from typing import Optional

class MedicineCreate(BaseModel):
    name: str
    category: Optional[str] = None
    quantity: int = 0
    low_stock_alert: int = 10
    price: float = 0
    expiry_date: Optional[str] = None
    supplier: Optional[str] = None

class MedicineResponse(MedicineCreate):
    id: int
    class Config:
        from_attributes = True
