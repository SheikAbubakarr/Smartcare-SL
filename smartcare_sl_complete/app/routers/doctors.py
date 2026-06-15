from fastapi import APIRouter, Depends, HTTPException, UploadFile, File 
import os
import shutil
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.doctor import Doctor
from app.schemas.doctor_schema import DoctorCreate, DoctorResponse
from app.core.dependencies import require_roles
router = APIRouter(prefix="/doctors", tags=["Doctors"])
@router.post("/", response_model=DoctorResponse)
def create_doctor(
    data: DoctorCreate,
    db: Session = Depends(get_db)
):
    new_doctor = Doctor(**data.model_dump())

    db.add(new_doctor)
    db.commit()
    db.refresh(new_doctor)

    return new_doctor
@router.get("/", response_model=list[DoctorResponse])
def get_all_items(db: Session = Depends(get_db)):
    return db.query(Doctor).all()

@router.get("/public")
def get_public_doctors(db: Session = Depends(get_db)):
    doctors = db.query(Doctor).all()

    return {
        "total_doctors": len(doctors),
        "doctors": doctors
    }
@router.get("/{doctor_id}/profile")
def doctor_profile(
    doctor_id: int,
    db: Session = Depends(get_db)
):
    doctor = db.query(Doctor).filter(
        Doctor.id == doctor_id
    ).first()

    if not doctor:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found"
        )

    return {
        "name": doctor.full_name,
        "specialization": doctor.specialization,
        "qualification": getattr(doctor, "qualification", "Not Specified"),
        "experience": getattr(doctor, "experience", "Not Specified"),
        "phone": getattr(doctor, "phone", "Not Specified"),
        "email": getattr(doctor, "email", "Not Specified"),
        "photo_url": doctor.photo_url,
        "status": "Available"
    }
@router.get("/specialization/{specialization}")
def doctors_by_specialization(
    specialization: str,
    db: Session = Depends(get_db)
):
    doctors = db.query(Doctor).filter(
        Doctor.specialization.ilike(f"%{specialization}%")
    ).all()

    return {
        "specialization": specialization,
        "count": len(doctors),
        "doctors": doctors
    }
@router.get("/available")
def available_doctors(db: Session = Depends(get_db)):
    doctors = db.query(Doctor).filter(
        Doctor.is_available == True
    ).all()

    return {
        "available_doctors": len(doctors),
        "doctors": doctors
    }

@router.post("/{doctor_id}/upload-photo")
def upload_doctor_photo(
    doctor_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()

    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")

    upload_dir = "uploads/doctors"
    os.makedirs(upload_dir, exist_ok=True)

    filename = f"doctor_{doctor_id}_{file.filename}"
    file_path = os.path.join(upload_dir, filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    db.query(Doctor).filter(Doctor.id == doctor_id).update(
        {"photo_url": file_path}
    )

    db.commit()

    return {
        "message": "Doctor photo uploaded successfully",
        "doctor_id": doctor_id,
        "photo_url": file_path
    }
@router.get("/{item_id}", response_model=DoctorResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(Doctor).filter(Doctor.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Doctors record not found")
    return item


@router.put("/{item_id}", response_model=DoctorResponse)
def update_item(item_id: int, data: DoctorCreate, db: Session = Depends(get_db)):
    item = db.query(Doctor).filter(Doctor.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Doctors record not found")

    for key, value in data.model_dump().items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(Doctor).filter(Doctor.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Doctors record not found")

    db.delete(item)
    db.commit()
    return {"message": "Doctors record deleted successfully"}
