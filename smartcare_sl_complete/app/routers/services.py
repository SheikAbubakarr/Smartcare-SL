from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.service import ClinicService
from app.schemas.service_schema import ServiceCreate, ServiceResponse

router = APIRouter(prefix="/services", tags=["Clinic Services"])


@router.post("/", response_model=ServiceResponse)
def create_item(data: ServiceCreate, db: Session = Depends(get_db)):
    item = ClinicService(**data.model_dump())

    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/", response_model=list[ServiceResponse])
def get_all_items(db: Session = Depends(get_db)):
    return db.query(ClinicService).all()


@router.get("/{item_id}", response_model=ServiceResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(ClinicService).filter(ClinicService.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Clinic Services record not found")
    return item


@router.put("/{item_id}", response_model=ServiceResponse)
def update_item(item_id: int, data: ServiceCreate, db: Session = Depends(get_db)):
    item = db.query(ClinicService).filter(ClinicService.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Clinic Services record not found")

    for key, value in data.model_dump().items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(ClinicService).filter(ClinicService.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Clinic Services record not found")

    db.delete(item)
    db.commit()
    return {"message": "Clinic Services record deleted successfully"}
