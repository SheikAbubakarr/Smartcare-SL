from pydantic import BaseModel

class NotificationCreate(BaseModel):
    recipient: str
    title: str
    message: str

class NotificationResponse(NotificationCreate):
    id: int
    is_sent: bool
    class Config:
        from_attributes = True
