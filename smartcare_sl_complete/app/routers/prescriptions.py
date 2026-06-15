from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.prescription import Prescription
from app.schemas.prescription_schema import PrescriptionCreate, PrescriptionResponse
from app.core.dependencies import require_roles
router = APIRouter(prefix="/prescriptions", tags=["Prescriptions"])


@router.post("/", response_model=PrescriptionResponse)
def create_item(
    data: PrescriptionCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_roles("Super Admin", "Clinic Admin", "Doctor"))
):
    item = Prescription(**data.model_dump())

    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/", response_model=list[PrescriptionResponse])
def get_all_items(db: Session = Depends(get_db)):
    return db.query(Prescription).all()


@router.get("/{item_id}", response_model=PrescriptionResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(Prescription).filter(Prescription.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Prescriptions record not found")
    return item


@router.put("/{item_id}", response_model=PrescriptionResponse)
def update_item(item_id: int, data: PrescriptionCreate, db: Session = Depends(get_db)):
    item = db.query(Prescription).filter(Prescription.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Prescriptions record not found")

    for key, value in data.model_dump().items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(Prescription).filter(Prescription.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Prescriptions record not found")

    db.delete(item)
    db.commit()
    return {"message": "Prescriptions record deleted successfully"}
