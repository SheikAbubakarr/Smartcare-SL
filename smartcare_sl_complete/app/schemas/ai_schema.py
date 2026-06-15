from pydantic import BaseModel
from typing import List


class SymptomCheckRequest(BaseModel):
    symptoms: List[str]


class SymptomCheckResponse(BaseModel):
    possible_condition: str
    confidence: str
    recommendation: str
    warning: str