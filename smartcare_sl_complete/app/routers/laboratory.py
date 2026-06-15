from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.lab import LabTest
from app.schemas.lab_schema import LabTestCreate, LabTestResponse

router = APIRouter(prefix="/laboratory", tags=["Laboratory"])


@router.post("/", response_model=LabTestResponse)
def create_item(data: LabTestCreate, db: Session = Depends(get_db)):
    item = LabTest(**data.model_dump())

    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/", response_model=list[LabTestResponse])
def get_all_items(db: Session = Depends(get_db)):
    return db.query(LabTest).all()


@router.get("/{item_id}", response_model=LabTestResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(LabTest).filter(LabTest.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Laboratory record not found")
    return item


@router.put("/{item_id}", response_model=LabTestResponse)
def update_item(item_id: int, data: LabTestCreate, db: Session = Depends(get_db)):
    item = db.query(LabTest).filter(LabTest.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Laboratory record not found")

    for key, value in data.model_dump().items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(LabTest).filter(LabTest.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Laboratory record not found")

    db.delete(item)
    db.commit()
    return {"message": "Laboratory record deleted successfully"}
