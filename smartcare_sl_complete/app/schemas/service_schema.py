from pydantic import BaseModel
from typing import Optional

class ServiceCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float = 0
    duration_minutes: int = 30
    is_available: bool = True

class ServiceResponse(ServiceCreate):
    id: int
    class Config:
        from_attributes = True
