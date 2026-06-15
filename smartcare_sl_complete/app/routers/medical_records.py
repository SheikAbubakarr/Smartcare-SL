from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.medical_record import MedicalRecord
from app.schemas.medical_record_schema import MedicalRecordCreate, MedicalRecordResponse
from app.core.dependencies import require_roles

router = APIRouter(prefix="/medical-records", tags=["Medical Records"])


@router.post("/", response_model=MedicalRecordResponse)
def create_item(
    data: MedicalRecordCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_roles("Super Admin", "Clinic Admin", "Doctor"))
):
    item = MedicalRecord(**data.model_dump())

    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/", response_model=list[MedicalRecordResponse])
def get_all_items(db: Session = Depends(get_db)):
    return db.query(MedicalRecord).all()


@router.get("/{item_id}", response_model=MedicalRecordResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(MedicalRecord).filter(MedicalRecord.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Medical Records record not found")
    return item


@router.put("/{item_id}", response_model=MedicalRecordResponse)
def update_item(item_id: int, data: MedicalRecordCreate, db: Session = Depends(get_db)):
    item = db.query(MedicalRecord).filter(MedicalRecord.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Medical Records record not found")

    for key, value in data.model_dump().items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(MedicalRecord).filter(MedicalRecord.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Medical Records record not found")

    db.delete(item)
    db.commit()
    return {"message": "Medical Records record deleted successfully"}
