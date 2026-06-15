from datetime import datetime

def generate_patient_number(patient_id: int) -> str:
    return f"PAT-{datetime.now().year}-{patient_id:04d}"

def generate_appointment_number(appointment_id: int) -> str:
    return f"APT-{datetime.now().year}-{appointment_id:04d}"

def generate_queue_number(appointment_id: int, priority: str = "Normal") -> str:
    prefix = "EMG" if priority.lower() in ["critical", "high", "emergency"] else "Q"
    return f"{prefix}-{appointment_id:03d}"
