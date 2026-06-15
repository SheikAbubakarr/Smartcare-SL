from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from fastapi.staticfiles import StaticFiles
from app.models.user import User
from app.models.patient import Patient
from app.models.doctor import Doctor
from app.models.service import ClinicService
from app.models.appointment import Appointment
from app.models.medical_record import MedicalRecord
from app.models.prescription import Prescription
from app.models.lab import LabTest
from app.models.pharmacy import Medicine
from app.models.billing import Bill
from app.models.notification import Notification
from app.models.emergency import EmergencyCase
from app.models.audit_log import AuditLog

from app.routers import auth, users, patients, doctors, services, appointments
from app.routers import medical_records, prescriptions, laboratory, pharmacy, billing
from app.routers import notifications, emergencies, dashboard, audit_logs
from app.routers import ai
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SmartCare SL API",
    description="Advanced Clinic Management System API for Sierra Leone",
    version="1.0.0"
)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(patients.router)
app.include_router(doctors.router)
app.include_router(services.router)
app.include_router(appointments.router)
app.include_router(medical_records.router)
app.include_router(prescriptions.router)
app.include_router(laboratory.router)
app.include_router(pharmacy.router)
app.include_router(billing.router)
app.include_router(notifications.router)
app.include_router(emergencies.router)
app.include_router(dashboard.router)
app.include_router(audit_logs.router)
app.include_router(ai.router)


@app.get("/", tags=["Home"])
def home():
    return {
        "message": "Welcome to SmartCare SL Advanced Clinic Management API",
        "status": "running",
        "database": "connected",
        "documentation": "/docs"
    }
