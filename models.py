from datetime import datetime

from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Text
from sqlalchemy.orm import relationship

from database import Base


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, index=True)
    email = Column(String, index=True, nullable=True)

    lab_documents = relationship("LabDocument", back_populates="patient")


class LabDocument(Base):
    __tablename__ = "lab_documents"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    original_filename = Column(String)
    content_type = Column(String)
    storage_path = Column(String)
    status = Column(String, default="pending", index=True)
    ocr_text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime, nullable=True)

    patient = relationship("Patient", back_populates="lab_documents")
    lab_results = relationship("LabResult", back_populates="lab_document")


class LabResult(Base):
    __tablename__ = "lab_results"

    id = Column(Integer, primary_key=True, index=True)
    lab_document_id = Column(Integer, ForeignKey("lab_documents.id"))
    test_name = Column(String, index=True)
    value = Column(String)
    unit = Column(String, nullable=True)
    reference_range = Column(String, nullable=True)

    lab_document = relationship("LabDocument", back_populates="lab_results")

