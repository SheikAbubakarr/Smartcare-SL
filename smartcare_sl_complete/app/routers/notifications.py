from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.notification import Notification
from app.schemas.notification_schema import NotificationCreate, NotificationResponse

router = APIRouter(prefix="/notifications", tags=["Notifications"])


async def send_notification_task(notification_id: int):
    # This simulates email/SMS sending using async programming.
    return True


@router.post("/", response_model=NotificationResponse)
async def create_notification(data: NotificationCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    notification = Notification(**data.model_dump(), is_sent=True)
    db.add(notification)
    db.commit()
    db.refresh(notification)
    background_tasks.add_task(send_notification_task, notification.id)
    return notification


@router.get("/", response_model=list[NotificationResponse])
def get_notifications(db: Session = Depends(get_db)):
    return db.query(Notification).all()
