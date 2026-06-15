from fastapi import APIRouter
from app.schemas.ai_schema import SymptomCheckRequest, SymptomCheckResponse

router = APIRouter(prefix="/ai", tags=["AI Health Assistant"])


@router.post("/symptom-check", response_model=SymptomCheckResponse)
def symptom_check(data: SymptomCheckRequest):
    symptoms = [symptom.lower() for symptom in data.symptoms]

    malaria_symptoms = {"fever", "headache", "body weakness", "chills", "vomiting"}
    typhoid_symptoms = {"fever", "stomach pain", "diarrhea", "headache", "loss of appetite"}
    flu_symptoms = {"cough", "sore throat", "runny nose", "fever", "body pain"}
    hypertension_symptoms = {"headache", "dizziness", "blurred vision", "chest pain"}

    symptom_set = set(symptoms)

    malaria_score = len(symptom_set.intersection(malaria_symptoms))
    typhoid_score = len(symptom_set.intersection(typhoid_symptoms))
    flu_score = len(symptom_set.intersection(flu_symptoms))
    hypertension_score = len(symptom_set.intersection(hypertension_symptoms))

    scores = {
        "Malaria": malaria_score,
        "Typhoid": typhoid_score,
        "Flu": flu_score,
        "Hypertension": hypertension_score
    }

    possible_condition = max(scores, key=scores.get)
    highest_score = scores[possible_condition]

    if highest_score >= 3:
        confidence = "High"
    elif highest_score == 2:
        confidence = "Medium"
    elif highest_score == 1:
        confidence = "Low"
    else:
        return {
            "possible_condition": "Unknown",
            "confidence": "Low",
            "recommendation": "Please visit a clinic for proper medical examination.",
            "warning": "This tool is not a medical diagnosis. It only gives basic guidance."
        }

    recommendations = {
        "Malaria": "Malaria test is recommended. Patient should visit the clinic as soon as possible.",
        "Typhoid": "Widal test or blood culture may be recommended by a health professional.",
        "Flu": "Rest, hydration, and medical consultation are recommended if symptoms persist.",
        "Hypertension": "Blood pressure check is recommended immediately."
    }

    return {
        "possible_condition": possible_condition,
        "confidence": confidence,
        "recommendation": recommendations[possible_condition],
        "warning": "This tool is not a final medical diagnosis. A qualified health worker must confirm."
    }