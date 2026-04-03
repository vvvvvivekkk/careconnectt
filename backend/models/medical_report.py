"""
Medical Report model
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class MedicalReport(Base):
    __tablename__ = "medical_reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    report_type = Column(String(100), default="general")  # blood_test, xray, mri, general
    report_date = Column(String(10), default="")  # YYYY-MM-DD
    extracted_data = Column(Text, default="{}")  # JSON
    analysis_result = Column(Text, default="{}")  # JSON
    risk_predictions = Column(Text, default="{}")  # JSON
    status = Column(String(20), default="uploaded")  # uploaded, processing, analyzed
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="medical_reports")
