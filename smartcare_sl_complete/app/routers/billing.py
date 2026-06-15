from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.billing import Bill
from app.schemas.billing_schema import BillCreate, BillResponse
from app.core.dependencies import require_roles

router = APIRouter(prefix="/billing", tags=["Billing"])


@router.post("/", response_model=BillResponse)
def create_bill(
    data: BillCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_roles("Super Admin", "Clinic Admin", "Accountant", "Receptionist"))
):
    total = data.service_fee + data.lab_fee + data.medicine_fee
    bill = Bill(**data.model_dump(), total_amount=total)
    db.add(bill)
    db.commit()
    db.refresh(bill)
    return bill


@router.get("/", response_model=list[BillResponse])
def get_bills(db: Session = Depends(get_db)):
    return db.query(Bill).all()


@router.put("/{bill_id}/status")
def update_payment_status(bill_id: int, status: str, db: Session = Depends(get_db)):
    bill = db.query(Bill).filter(Bill.id == bill_id).first()
    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")
    bill.payment_status = status
    db.commit()
    return {"message": "Payment status updated", "status": status}
