from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.pharmacy import Medicine
from app.schemas.pharmacy_schema import MedicineCreate, MedicineResponse
from app.core.dependencies import require_roles

router = APIRouter(prefix="/pharmacy", tags=["Pharmacy"])


@router.post("/", response_model=MedicineResponse)
def create_item(
    data: MedicineCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_roles("Super Admin", "Clinic Admin", "Pharmacist"))
):
    item = Medicine(**data.model_dump())

    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/", response_model=list[MedicineResponse])
def get_all_items(db: Session = Depends(get_db)):
    return db.query(Medicine).all()

@router.get("/low-stock")
def low_stock_medicines(db: Session = Depends(get_db)):
    medicines = db.query(Medicine).filter(Medicine.quantity <= 10).all()

    return {
        "low_stock_count": len(medicines),
        "medicines": medicines
    }

@router.get("/{item_id}", response_model=MedicineResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(Medicine).filter(Medicine.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Pharmacy record not found")
    return item


@router.put("/{item_id}", response_model=MedicineResponse)
def update_item(item_id: int, data: MedicineCreate, db: Session = Depends(get_db)):
    item = db.query(Medicine).filter(Medicine.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Pharmacy record not found")

    for key, value in data.model_dump().items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(Medicine).filter(Medicine.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Pharmacy record not found")

    db.delete(item)
    db.commit()
    return {"message": "Pharmacy record deleted successfully"}
