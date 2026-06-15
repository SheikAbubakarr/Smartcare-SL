from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.patient import Patient
from app.models.doctor import Doctor
from app.models.appointment import Appointment
from app.models.billing import Bill
from app.models.lab import LabTest
from app.models.pharmacy import Medicine

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary")
def dashboard_summary(db: Session = Depends(get_db)):
    total_revenue = sum(b.total_amount for b in db.query(Bill).filter(Bill.payment_status == "Paid").all())
    low_stock = db.query(Medicine).filter(Medicine.quantity <= Medicine.low_stock_alert).count()

    return {
        "total_patients": db.query(Patient).count(),
        "total_doctors": db.query(Doctor).count(),
        "total_appointments": db.query(Appointment).count(),
        "pending_appointments": db.query(Appointment).filter(Appointment.status == "Pending").count(),
        "completed_appointments": db.query(Appointment).filter(Appointment.status == "Completed").count(),
        "lab_tests": db.query(LabTest).count(),
        "total_revenue": total_revenue,
        "low_stock_medicines": low_stock,
        "sdg_alignment": "SDG 3 - Good Health and Well-being"
    }
