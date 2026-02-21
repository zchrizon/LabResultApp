from datetime import datetime
from typing import List
from typing import Optional

from pydantic import BaseModel


class PatientCreate(BaseModel):
    full_name: str
    email: Optional[str] = None


class PatientRead(BaseModel):
    id: int
    full_name: str
    email: Optional[str] = None

    class Config:
        orm_mode = True


class LabResultRead(BaseModel):
    id: int
    test_name: str
    value: str
    unit: Optional[str] = None
    reference_range: Optional[str] = None

    class Config:
        orm_mode = True


class LabDocumentRead(BaseModel):
    id: int
    original_filename: str
    status: str
    ocr_text: Optional[str] = None
    created_at: datetime
    processed_at: Optional[datetime] = None
    patient: PatientRead
    lab_results: List[LabResultRead] = []

    class Config:
        orm_mode = True

