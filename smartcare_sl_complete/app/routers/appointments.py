from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.appointment import Appointment
from app.schemas.appointment_schema import AppointmentCreate, AppointmentResponse

router = APIRouter(prefix="/appointments", tags=["Appointments"])


@router.post("/", response_model=AppointmentResponse)
def create_item(data: AppointmentCreate, db: Session = Depends(get_db)):
    item = Appointment(**data.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    from app.utils.generators import generate_appointment_number, generate_queue_number
    item.appointment_number = generate_appointment_number(item.id)
    item.queue_number = generate_queue_number(item.id, item.priority)

    db.commit()
    db.refresh(item)
    return item


@router.get("/", response_model=list[AppointmentResponse])
def get_all_items(db: Session = Depends(get_db)):
    return db.query(Appointment).all()


@router.get("/{item_id}", response_model=AppointmentResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(Appointment).filter(Appointment.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Appointments record not found")
    return item


@router.put("/{item_id}", response_model=AppointmentResponse)
def update_item(item_id: int, data: AppointmentCreate, db: Session = Depends(get_db)):
    item = db.query(Appointment).filter(Appointment.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Appointments record not found")

    for key, value in data.model_dump().items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(Appointment).filter(Appointment.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Appointments record not found")

    db.delete(item)
    db.commit()
    return {"message": "Appointments record deleted successfully"}
@router.put("/{appointment_id}/confirm")
def confirm_appointment(appointment_id: int, db: Session = Depends(get_db)):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()

    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    appointment.status = "Confirmed"
    db.commit()
    db.refresh(appointment)

    return {
        "message": "Appointment confirmed successfully",
        "appointment": appointment
    }


@router.put("/{appointment_id}/complete")
def complete_appointment(appointment_id: int, db: Session = Depends(get_db)):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()

    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    appointment.status = "Completed"
    db.commit()
    db.refresh(appointment)

    return {
        "message": "Appointment completed successfully",
        "appointment": appointment
    }


@router.put("/{appointment_id}/cancel")
def cancel_appointment(appointment_id: int, db: Session = Depends(get_db)):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()

    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    appointment.status = "Cancelled"
    db.commit()
    db.refresh(appointment)

    return {
        "message": "Appointment cancelled successfully",
        "appointment": appointment
    }