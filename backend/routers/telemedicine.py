"""
Telemedicine Router — Doctor search, consultations, video calls, prescriptions
"""
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from database import get_db
from security import get_current_user
from models.user import User, Doctor
from models.consultation import Consultation, Prescription
from models.appointment import Appointment

router = APIRouter(prefix="/api", tags=["Telemedicine"])


# --- Schemas ---
class ConsultationCreate(BaseModel):
    doctor_id: int
    reason: str
    appointment_id: Optional[int] = None


class ConsultationUpdate(BaseModel):
    diagnosis: Optional[str] = None
    treatment_plan: Optional[str] = None
    status: Optional[str] = None


class PrescriptionCreate(BaseModel):
    consultation_id: int
    medication: str
    dosage: str = ""
    frequency: str = ""
    duration: str = ""
    notes: str = ""


# --- Routes ---
@router.get("/doctors")
def list_doctors(specialization: Optional[str] = None, search: Optional[str] = None, db: Session = Depends(get_db)):
    """List doctors, optionally filtered by specialization or name search."""
    query = db.query(Doctor).filter(Doctor.is_available == True)

    if specialization:
        query = query.filter(Doctor.specialization.ilike(f"%{specialization}%"))

    doctors = query.all()
    result = []
    for doc in doctors:
        if search and search.lower() not in doc.user.full_name.lower():
            continue
        result.append({
            "id": doc.id,
            "user_id": doc.user_id,
            "name": doc.user.full_name,
            "email": doc.user.email,
            "specialization": doc.specialization,
            "qualification": doc.qualification,
            "experience_years": doc.experience_years,
            "consultation_fee": doc.consultation_fee,
            "rating": doc.rating,
            "total_reviews": doc.total_reviews,
            "bio": doc.bio,
            "hospital": doc.hospital,
            "is_available": doc.is_available,
        })

    return {"doctors": result, "total": len(result)}


@router.get("/doctors/{doctor_id}")
def get_doctor(doctor_id: int, db: Session = Depends(get_db)):
    """Get detailed doctor profile."""
    doc = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Doctor not found")

    return {
        "id": doc.id,
        "user_id": doc.user_id,
        "name": doc.user.full_name,
        "email": doc.user.email,
        "phone": doc.user.phone,
        "specialization": doc.specialization,
        "qualification": doc.qualification,
        "experience_years": doc.experience_years,
        "consultation_fee": doc.consultation_fee,
        "rating": doc.rating,
        "total_reviews": doc.total_reviews,
        "bio": doc.bio,
        "hospital": doc.hospital,
        "available_slots": doc.available_slots,
    }


@router.post("/consultations")
def create_consultation(req: ConsultationCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Create a new consultation with a Jitsi Meet link."""
    doctor = db.query(Doctor).filter(Doctor.id == req.doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")

    room_id = f"healthsync-{uuid.uuid4().hex[:12]}"
    meeting_link = f"https://meet.jit.si/{room_id}"

    consultation = Consultation(
        appointment_id=req.appointment_id,
        doctor_id=req.doctor_id,
        patient_id=current_user.id,
        meeting_link=f"/video-call?room={room_id}",
        meeting_room_id=room_id,
        reason=req.reason
    )
    db.add(consultation)
    db.commit()
    db.refresh(consultation)

    # Update final meeting link with the DB ID
    consultation.meeting_link = f"/video-call?room={room_id}&id={consultation.id}"
    db.commit()

    return {
        "id": consultation.id,
        "meeting_link": meeting_link,
        "room_id": room_id,
        "doctor": doctor.user.full_name,
        "status": consultation.status,
        "message": "Consultation created. Share the meeting link with your doctor.",
    }


@router.get("/consultations")
def list_consultations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get user's consultation history."""
    if current_user.role == "doctor" and current_user.doctor_profile:
        consultations = db.query(Consultation).filter(
            Consultation.doctor_id == current_user.doctor_profile.id
        ).order_by(Consultation.created_at.desc()).all()
    else:
        consultations = db.query(Consultation).filter(
            Consultation.patient_id == current_user.id
        ).order_by(Consultation.created_at.desc()).all()

    return {
        "consultations": [
            {
                "id": c.id,
                "meeting_link": c.meeting_link,
                "room_id": c.meeting_room_id,
                "diagnosis": c.diagnosis,
                "treatment_plan": c.treatment_plan,
                "reason": c.reason,
                "status": c.status,
                "created_at": str(c.created_at),
                "doctor_id": c.doctor_id,
                "doctor_name": c.doctor.user.full_name,
                "doctor_specialization": c.doctor.specialization,
                "patient_id": c.patient_id,
                "patient_name": c.patient.full_name,
            }
            for c in consultations
        ]
    }


@router.get("/consultations/{consultation_id}")
def get_consultation(consultation_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get a single consultation by ID."""
    c = db.query(Consultation).filter(Consultation.id == consultation_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Consultation not found")

    return {
        "id": c.id,
        "meeting_link": c.meeting_link,
        "room_id": c.meeting_room_id,
        "diagnosis": c.diagnosis,
        "treatment_plan": c.treatment_plan,
        "reason": c.reason,
        "status": c.status,
        "created_at": str(c.created_at),
        "doctor_id": c.doctor_id,
        "doctor_name": c.doctor.user.full_name,
        "doctor_specialization": c.doctor.specialization,
        "patient_id": c.patient_id,
        "patient_name": c.patient.full_name,
    }


@router.put("/consultations/{consultation_id}")
def update_consultation(consultation_id: int, req: ConsultationUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Update consultation with diagnosis/treatment (doctor only)."""
    consultation = db.query(Consultation).filter(Consultation.id == consultation_id).first()
    if not consultation:
        raise HTTPException(status_code=404, detail="Consultation not found")

    if req.diagnosis is not None:
        consultation.diagnosis = req.diagnosis
    if req.treatment_plan is not None:
        consultation.treatment_plan = req.treatment_plan
    if req.status is not None:
        consultation.status = req.status

    db.commit()
    return {"message": "Consultation updated"}


@router.get("/consultations/{consultation_id}/prescription")
def get_prescription(consultation_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get prescriptions for a consultation."""
    prescriptions = db.query(Prescription).filter(
        Prescription.consultation_id == consultation_id
    ).all()
    return {
        "prescriptions": [
            {
                "id": p.id,
                "medication": p.medication,
                "dosage": p.dosage,
                "frequency": p.frequency,
                "duration": p.duration,
                "notes": p.notes,
            }
            for p in prescriptions
        ]
    }


@router.post("/prescriptions")
def add_prescription(req: PrescriptionCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Add a prescription to a consultation (doctor only)."""
    prescription = Prescription(
        consultation_id=req.consultation_id,
        medication=req.medication,
        dosage=req.dosage,
        frequency=req.frequency,
        duration=req.duration,
        notes=req.notes,
    )
    db.add(prescription)
    db.commit()
    db.refresh(prescription)
    return {"message": "Prescription added", "id": prescription.id}
