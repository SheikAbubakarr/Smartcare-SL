from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.emergency import EmergencyCase
from app.schemas.emergency_schema import EmergencyCreate, EmergencyResponse

router = APIRouter(prefix="/emergencies", tags=["Emergency Cases"])


@router.post("/", response_model=EmergencyResponse)
def create_item(data: EmergencyCreate, db: Session = Depends(get_db)):
    item = EmergencyCase(**data.model_dump())

    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/", response_model=list[EmergencyResponse])
def get_all_items(db: Session = Depends(get_db)):
    return db.query(EmergencyCase).all()


@router.get("/queue")
def emergency_queue(db: Session = Depends(get_db)):
    emergencies = (
        db.query(EmergencyCase)
        .filter(EmergencyCase.status == "Waiting")
        .all()
    )

    return {
        "waiting_cases": len(emergencies),
        "cases": emergencies
    }


@router.get("/{item_id}", response_model=EmergencyResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(EmergencyCase).filter(EmergencyCase.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Emergency Cases record not found")
    return item


@router.put("/{item_id}", response_model=EmergencyResponse)
def update_item(item_id: int, data: EmergencyCreate, db: Session = Depends(get_db)):
    item = db.query(EmergencyCase).filter(EmergencyCase.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Emergency Cases record not found")

    for key, value in data.model_dump().items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(EmergencyCase).filter(EmergencyCase.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Emergency Cases record not found")

    db.delete(item)
    db.commit()
    return {"message": "Emergency Cases record deleted successfully"}

