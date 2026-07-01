from pydantic import BaseModel, EmailStr
from typing import List, Optional


class Document(BaseModel):
    filename: str
    text: str
    metadata: Optional[dict] = None


class Applicant(BaseModel):
    first_name: str
    last_name: str
    dob: Optional[str] = None
    email: Optional[EmailStr] = None
    id_number: Optional[str] = None


class KYCResult(BaseModel):
    applicant: Applicant
    verified: bool
    confidence: float
    issues: List[str] = []
