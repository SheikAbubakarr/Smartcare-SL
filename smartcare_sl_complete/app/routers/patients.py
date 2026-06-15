from fastapi import APIRouter, Depends, HTTPException,UploadFile,File
import shutil
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.patient import Patient
from app.schemas.patient_schema import PatientCreate, PatientResponse
from sqlalchemy import or_
from app.models.appointment import Appointment
from app.models.prescription import Prescription
from app.models.medical_record import MedicalRecord
from app.core.dependencies import require_roles
from fastapi.responses import FileResponse
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import os
from app.models.appointment import Appointment
from app.models.prescription import Prescription
from app.models.emergency import EmergencyCase
from app.models.medical_record import MedicalRecord
from app.models.audit_log import AuditLog
from app.utils.generators import generate_patient_number
import qrcode
from fastapi.responses import FileResponse
from PIL import Image, ImageDraw, ImageFont
router = APIRouter(prefix="/patients", tags=["Patients"])


@router.post("/", response_model=PatientResponse)
def create_item(
    data: PatientCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_roles("Super Admin", "Clinic Admin", "Receptionist"))
):
    item = Patient(**data.model_dump())

    db.add(item)
    db.commit()
    db.refresh(item)

    item.patient_number = generate_patient_number(item.id)

    db.commit()
    db.refresh(item)

    audit = AuditLog(
        user_email=current_user.email,
        action="CREATE_PATIENT",
        module="PATIENTS"
    )

    db.add(audit)
    db.commit()

    return item



@router.get("/", response_model=list[PatientResponse])
def get_all_items(db: Session = Depends(get_db)):
    return db.query(Patient).all()

@router.get("/search/")
def search_patients(query: str, db: Session = Depends(get_db)):
    patients = db.query(Patient).filter(
        or_(
            Patient.full_name.ilike(f"%{query}%"),
            Patient.phone.ilike(f"%{query}%"),
            Patient.patient_number.ilike(f"%{query}%")
        )
    ).all()

    return {
        "total_results": len(patients),
        "results": patients
    }


@router.get("/{patient_id}/history")
def patient_history(patient_id: int, db: Session = Depends(get_db)):
    appointments = db.query(Appointment).filter(
        Appointment.patient_id == patient_id
    ).all()

    medical_records = db.query(MedicalRecord).filter(
        MedicalRecord.patient_id == patient_id
    ).all()

    medical_record_ids = [record.id for record in medical_records]

    prescriptions = db.query(Prescription).filter(
        Prescription.medical_record_id.in_(medical_record_ids)
    ).all()

    return {
        "patient_id": patient_id,
        "appointments": appointments,
        "medical_records": medical_records,
        "prescriptions": prescriptions
        
    }
@router.get("/{patient_id}/report")
def generate_patient_report(patient_id: int, db: Session = Depends(get_db)):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from datetime import datetime

    patient = db.query(Patient).filter(Patient.id == patient_id).first()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    appointments = db.query(Appointment).filter(Appointment.patient_id == patient_id).all()

    medical_records = db.query(MedicalRecord).filter(
        MedicalRecord.patient_id == patient_id
    ).all()

    medical_record_ids = [record.id for record in medical_records]

    prescriptions = db.query(Prescription).filter(
        Prescription.medical_record_id.in_(medical_record_ids)
    ).all()

    emergencies = db.query(EmergencyCase).filter(
        EmergencyCase.patient_id == patient_id
    ).all()

    reports_dir = "reports"
    os.makedirs(reports_dir, exist_ok=True)

    filename = f"{reports_dir}/patient_{patient_id}_report.pdf"

    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    content = []

    header_data = [
        ["SMARTCARE SL CLINIC CENTER"],
        ["Advanced Healthcare Management System"],
        ["Freetown, Sierra Leone | Tel: +232 78 000 000 | Email: info@smartcare.sl"],
        ["OFFICIAL PATIENT MEDICAL REPORT"]
    ]

    header_table = Table(header_data, colWidths=[500])
    header_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 18),
        ("FONTSIZE", (0, 1), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
    ]))

    content.append(header_table)
    content.append(Spacer(1, 15))

    content.append(Paragraph(f"Generated On: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles["BodyText"]))
    content.append(Spacer(1, 15))

    patient_data = [
        ["Field", "Value"],
        ["Patient Number", patient.patient_number or "N/A"],
        ["Full Name", patient.full_name or "N/A"],
        ["Gender", patient.gender or "N/A"],
        ["Date of Birth", str(patient.date_of_birth or "N/A")],
        ["Phone", patient.phone or "N/A"],
        ["Blood Group", patient.blood_group or "N/A"],
        ["Address", patient.address or "N/A"],
        ["Allergies", patient.allergies or "N/A"],
        ["Chronic Diseases", patient.chronic_diseases or "N/A"],
    ]

    patient_table = Table(patient_data, colWidths=[160, 330])
    patient_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))

    content.append(Paragraph("Patient Information", styles["Heading2"]))
    content.append(patient_table)
    content.append(Spacer(1, 20))

    summary_data = [
        ["Report Section", "Total"],
        ["Appointments", str(len(appointments))],
        ["Medical Records", str(len(medical_records))],
        ["Prescriptions", str(len(prescriptions))],
        ["Emergency Cases", str(len(emergencies))],
    ]

    summary_table = Table(summary_data, colWidths=[250, 100])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkgreen),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ]))

    content.append(Paragraph("Report Summary", styles["Heading2"]))
    content.append(summary_table)
    content.append(Spacer(1, 20))

    content.append(Paragraph("Appointments", styles["Heading2"]))
    if appointments:
        for appt in appointments:
            content.append(Paragraph(
                f"{appt.appointment_number} | Date: {appt.appointment_date} | "
                f"Time: {appt.appointment_time} | Status: {appt.status} | Reason: {appt.reason}",
                styles["BodyText"]
            ))
    else:
        content.append(Paragraph("No appointments found.", styles["BodyText"]))

    content.append(Spacer(1, 15))

    content.append(Paragraph("Medical Records", styles["Heading2"]))
    if medical_records:
        for record in medical_records:
            content.append(Paragraph(
                f"Diagnosis: {record.diagnosis} | Treatment: {record.treatment} | Notes: {record.notes}",
                styles["BodyText"]
            ))
    else:
        content.append(Paragraph("No medical records found.", styles["BodyText"]))

    content.append(Spacer(1, 15))

    content.append(Paragraph("Prescriptions", styles["Heading2"]))
    if prescriptions:
        for prescription in prescriptions:
            content.append(Paragraph(
                f"Medicine: {prescription.medicine_name} | Dosage: {prescription.dosage} | "
                f"Frequency: {prescription.frequency} | Duration: {prescription.duration}",
                styles["BodyText"]
            ))
    else:
        content.append(Paragraph("No prescriptions found.", styles["BodyText"]))

    content.append(Spacer(1, 15))

    content.append(Paragraph("Emergency Cases", styles["Heading2"]))
    if emergencies:
        for case in emergencies:
            content.append(Paragraph(
                f"Type: {case.emergency_type} | Severity: {case.severity} | Status: {case.status}",
                styles["BodyText"]
            ))
    else:
        content.append(Paragraph("No emergency cases found.", styles["BodyText"]))

    content.append(Spacer(1, 30))

    stamp_data = [
        ["Doctor / Medical Officer", "Official Clinic Stamp"],
        ["\n\nSignature: ______________________\nDate: _____________", "\n\nSTAMP AREA\n\n"]
    ]

    stamp_table = Table(stamp_data, colWidths=[250, 250])
    stamp_table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ]))

    content.append(stamp_table)
    content.append(Spacer(1, 20))

    footer_data = [
        ["Generated by SmartCare SL Healthcare Management System | SDG 3: Good Health and Well-being"]
    ]

    footer_table = Table(footer_data, colWidths=[500])
    footer_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    content.append(footer_table)

    doc.build(content)

    return FileResponse(
        filename,
        media_type="application/pdf",
        filename=f"patient_{patient_id}_report.pdf"
    )
@router.get("/{patient_id}/qr-card")
def generate_patient_qr_card(patient_id: int, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    qr_dir = "qr_cards"
    os.makedirs(qr_dir, exist_ok=True)

    qr_data = f"""
SMARTCARE SL PATIENT CARD
Patient Number: {patient.patient_number}
Name: {patient.full_name}
Gender: {patient.gender}
Phone: {patient.phone}
Blood Group: {patient.blood_group}
Emergency Contact: {patient.emergency_contact}
"""

    qr = qrcode.make(qr_data)

    filename = f"{qr_dir}/patient_{patient_id}_qr.png"
    qr.save(filename)

    return FileResponse(
        filename,
        media_type="image/png",
        filename=f"patient_{patient_id}_qr.png"
    )
@router.get("/{patient_id}/id-card")
def generate_patient_id_card(patient_id: int, db: Session = Depends(get_db)):
    from PIL import Image, ImageDraw, ImageFont
    from datetime import datetime

    patient = db.query(Patient).filter(Patient.id == patient_id).first()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    card_dir = "patient_cards"
    os.makedirs(card_dir, exist_ok=True)

    card_width = 1000
    card_height = 600

    card = Image.new("RGB", (card_width, card_height), color=(245, 248, 255))
    draw = ImageDraw.Draw(card)

    try:
        title_font = ImageFont.truetype("arial.ttf", 46)
        subtitle_font = ImageFont.truetype("arial.ttf", 26)
        label_font = ImageFont.truetype("arial.ttf", 24)
        value_font = ImageFont.truetype("arial.ttf", 26)
        small_font = ImageFont.truetype("arial.ttf", 20)
    except:
        title_font = ImageFont.load_default()
        subtitle_font = ImageFont.load_default()
        label_font = ImageFont.load_default()
        value_font = ImageFont.load_default()
        small_font = ImageFont.load_default()

    # Header
    draw.rectangle([(0, 0), (card_width, 120)], fill=(0, 51, 153))
    draw.text((35, 25), "SMARTCARE SL", fill="white", font=title_font)
    draw.text((40, 78), "PATIENT IDENTIFICATION CARD", fill=(220, 235, 255), font=subtitle_font)

    # Verified badge
    draw.rounded_rectangle([(760, 25), (950, 85)], radius=15, fill=(255, 255, 255))
    draw.text((790, 43), "VERIFIED", fill=(0, 51, 153), font=subtitle_font)

    # Photo area
    draw.rounded_rectangle(
        [(40, 160), (260, 390)],
        radius=20,
        fill=(230, 235, 245),
        outline=(0, 51, 153),
        width=4
    )

    try:
     if patient.photo_url and os.path.exists(patient.photo_url):
        patient_photo = Image.open(patient.photo_url).convert("RGB")
        patient_photo = patient_photo.resize((200, 210))
        card.paste(patient_photo, (50, 170))
     else:
        raise Exception("No photo found")
    except:
     draw.text((90, 255), "PATIENT", fill=(80, 80, 80), font=subtitle_font)
     draw.text((100, 290), "PHOTO", fill=(80, 80, 80), font=subtitle_font)

    # QR code
    qr_data = f"""
SMARTCARE SL PATIENT CARD
Patient Number: {patient.patient_number}
Name: {patient.full_name}
Gender: {patient.gender}
Phone: {patient.phone}
Blood Group: {patient.blood_group}
Emergency Contact: {patient.emergency_contact}
"""

    qr = qrcode.make(qr_data)
    qr = qr.resize((220, 220))
    card.paste(qr, (730, 175))

    draw.text((755, 405), "Scan for patient details", fill=(0, 51, 153), font=small_font)

    # Patient details
    x_label = 310
    x_value = 530
    y = 165
    gap = 48

    details = [
        ("Patient No:", patient.patient_number or "N/A"),
        ("Full Name:", patient.full_name or "N/A"),
        ("Gender:", patient.gender or "N/A"),
        ("Phone:", patient.phone or "N/A"),
        ("Blood Group:", patient.blood_group or "N/A"),
        ("Emergency:", patient.emergency_contact or "N/A"),
    ]

    for label, value in details:
        draw.text((x_label, y), label, fill=(0, 51, 153), font=label_font)
        draw.text((x_value, y), str(value), fill=(20, 20, 20), font=value_font)
        y += gap

    # Divider
    draw.line([(40, 430), (960, 430)], fill=(0, 51, 153), width=3)

    # Card metadata
    draw.text(
        (50, 455),
        f"Card ID: SC-PAT-{patient.id:04d}",
        fill=(0, 51, 153),
        font=small_font
    )

    draw.text(
        (50, 485),
        f"Issued On: {datetime.now().strftime('%Y-%m-%d')}",
        fill=(0, 51, 153),
        font=small_font
    )

    draw.text(
        (620, 455),
        "Authorized Signature:",
        fill=(0, 51, 153),
        font=small_font
    )

    draw.line([(620, 500), (930, 500)], fill=(0, 51, 153), width=2)

    # Footer
    draw.rectangle([(0, 540), (card_width, 600)], fill=(0, 51, 153))
    draw.text(
        (35, 558),
        "Official SmartCare SL Patient Card | SDG 3: Good Health and Well-being",
        fill="white",
        font=small_font
    )

    filename = f"{card_dir}/patient_{patient_id}_card.png"
    card.save(filename)

    return FileResponse(
        filename,
        media_type="image/png",
        filename=f"patient_{patient_id}_card.png"
    )
@router.post("/{patient_id}/upload-photo")
def upload_patient_photo(
    patient_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    upload_dir = "uploads/patients"
    os.makedirs(upload_dir, exist_ok=True)

    filename = f"patient_{patient_id}_{file.filename}"
    file_path = os.path.join(upload_dir, filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    db.query(Patient).filter(Patient.id == patient_id).update(
        {"photo_url": file_path}
    )

    db.commit()

    return {
        "message": "Patient photo uploaded successfully",
        "patient_id": patient_id,
        "photo_url": file_path
    }
@router.get("/{item_id}", response_model=PatientResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(Patient).filter(Patient.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Patients record not found")
    return item


@router.put("/{item_id}", response_model=PatientResponse)
def update_item(item_id: int, data: PatientCreate, db: Session = Depends(get_db)):
    item = db.query(Patient).filter(Patient.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Patients record not found")

    for key, value in data.model_dump().items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(Patient).filter(Patient.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Patients record not found")

    db.delete(item)
    db.commit()
    return {"message": "Patients record deleted successfully"}
