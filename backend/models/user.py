"""
User, Doctor, and Patient models
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Float, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), default="patient")  # patient, doctor, admin
    phone = Column(String(20))
    date_of_birth = Column(String(10))
    gender = Column(String(20))
    medical_conditions = Column(Text, default="[]")  # JSON array
    allergies = Column(Text, default="[]")  # JSON array
    location = Column(String(255), default="")
    avatar_url = Column(String(500), default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

    # Relationships
    doctor_profile = relationship("Doctor", back_populates="user", uselist=False)
    appointments_as_patient = relationship("Appointment", foreign_keys="Appointment.patient_id", back_populates="patient")
    medical_reports = relationship("MedicalReport", back_populates="user")
    cycle_entries = relationship("CycleEntry", back_populates="user")
    health_alerts = relationship("HealthAlert", back_populates="user")
    notifications = relationship("Notification", back_populates="user")
    consultations_as_patient = relationship("Consultation", foreign_keys="Consultation.patient_id", back_populates="patient")


class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    specialization = Column(String(255), nullable=False)
    qualification = Column(String(500))
    experience_years = Column(Integer, default=0)
    consultation_fee = Column(Float, default=0.0)
    available_slots = Column(Text, default="[]")  # JSON array of time slots
    rating = Column(Float, default=4.5)
    total_reviews = Column(Integer, default=0)
    bio = Column(Text, default="")
    hospital = Column(String(255), default="")
    is_available = Column(Boolean, default=True)

    # Relationships
    user = relationship("User", back_populates="doctor_profile")
    appointments = relationship("Appointment", back_populates="doctor")
    consultations = relationship("Consultation", back_populates="doctor")
