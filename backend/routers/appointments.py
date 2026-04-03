"""
Appointments Router — Schedule, reschedule, cancel, reminders
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from database import get_db
from security import get_current_user
from models.user import User, Doctor
from models.appointment import Appointment
from services.notification import create_notification

router = APIRouter(prefix="/api/appointments", tags=["Appointments"])


class AppointmentCreate(BaseModel):
    doctor_id: int
    appointment_date: str  # YYYY-MM-DD
    appointment_time: str  # HH:MM
    reason: str = ""


class AppointmentUpdate(BaseModel):
    appointment_date: Optional[str] = None
    appointment_time: Optional[str] = None
    reason: Optional[str] = None
    notes: Optional[str] = None
    status: Optional[str] = None


@router.post("")
def schedule_appointment(req: AppointmentCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Schedule a new appointment."""
    doctor = db.query(Doctor).filter(Doctor.id == req.doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")

    appointment = Appointment(
        patient_id=current_user.id,
        doctor_id=req.doctor_id,
        appointment_date=req.appointment_date,
        appointment_time=req.appointment_time,
        reason=req.reason,
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)

    # Notify doctor
    create_notification(
        db, doctor.user_id, "appointment",
        "📅 New Appointment",
        f"{current_user.full_name} scheduled an appointment for {req.appointment_date} at {req.appointment_time}.",
        link="/appointments"
    )

    return {
        "id": appointment.id,
        "doctor": doctor.user.full_name,
        "specialization": doctor.specialization,
        "date": appointment.appointment_date,
        "time": appointment.appointment_time,
        "status": appointment.status,
        "message": "Appointment scheduled successfully",
    }


@router.get("")
def list_appointments(status: Optional[str] = None, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get user's appointments."""
    if current_user.role == "doctor" and current_user.doctor_profile:
        query = db.query(Appointment).filter(
            Appointment.doctor_id == current_user.doctor_profile.id
        )
    else:
        query = db.query(Appointment).filter(
            Appointment.patient_id == current_user.id
        )

    if status:
        query = query.filter(Appointment.status == status)

    appointments = query.order_by(Appointment.appointment_date.desc()).all()

    result = []
    for appt in appointments:
        doctor = db.query(Doctor).filter(Doctor.id == appt.doctor_id).first()
        result.append({
            "id": appt.id,
            "doctor_id": appt.doctor_id,
            "doctor_name": doctor.user.full_name if doctor else "",
            "specialization": doctor.specialization if doctor else "",
            "patient_id": appt.patient_id,
            "date": appt.appointment_date,
            "time": appt.appointment_time,
            "status": appt.status,
            "reason": appt.reason,
            "notes": appt.notes,
            "created_at": str(appt.created_at),
        })

    return {"appointments": result, "total": len(result)}


@router.put("/{appointment_id}")
def update_appointment(appointment_id: int, req: AppointmentUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Reschedule or update an appointment."""
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    # Verify ownership
    if appointment.patient_id != current_user.id:
        if not (current_user.role == "doctor" and current_user.doctor_profile and
                appointment.doctor_id == current_user.doctor_profile.id):
            raise HTTPException(status_code=403, detail="Not authorized")

    old_date = appointment.appointment_date
    old_time = appointment.appointment_time

    for field, value in req.dict(exclude_none=True).items():
        setattr(appointment, field, value)

    if req.appointment_date or req.appointment_time:
        appointment.status = "rescheduled"
        appointment.reminder_sent = False

        # Notify about reschedule
        doctor = db.query(Doctor).filter(Doctor.id == appointment.doctor_id).first()
        if doctor:
            create_notification(
                db, doctor.user_id, "appointment",
                "📅 Appointment Rescheduled",
                f"Appointment moved from {old_date} {old_time} to {appointment.appointment_date} {appointment.appointment_time}.",
            )
        create_notification(
            db, appointment.patient_id, "appointment",
            "📅 Appointment Rescheduled",
            f"Your appointment has been rescheduled to {appointment.appointment_date} at {appointment.appointment_time}.",
        )

    db.commit()
    return {"message": "Appointment updated", "status": appointment.status}


@router.delete("/{appointment_id}")
def cancel_appointment(appointment_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Cancel an appointment."""
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    if appointment.patient_id != current_user.id:
        if not (current_user.role == "doctor" and current_user.doctor_profile and
                appointment.doctor_id == current_user.doctor_profile.id):
            raise HTTPException(status_code=403, detail="Not authorized")

    appointment.status = "cancelled"
    db.commit()

    # Notify
    doctor = db.query(Doctor).filter(Doctor.id == appointment.doctor_id).first()
    if doctor:
        create_notification(
            db, doctor.user_id, "appointment",
            "❌ Appointment Cancelled",
            f"Appointment on {appointment.appointment_date} has been cancelled.",
        )

    return {"message": "Appointment cancelled"}


@router.get("/reminders")
def get_reminders(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get upcoming appointment reminders."""
    today = datetime.now().strftime("%Y-%m-%d")

    if current_user.role == "doctor" and current_user.doctor_profile:
        appointments = db.query(Appointment).filter(
            Appointment.doctor_id == current_user.doctor_profile.id,
            Appointment.appointment_date >= today,
            Appointment.status.in_(["scheduled", "rescheduled"]),
        ).order_by(Appointment.appointment_date).limit(10).all()
    else:
        appointments = db.query(Appointment).filter(
            Appointment.patient_id == current_user.id,
            Appointment.appointment_date >= today,
            Appointment.status.in_(["scheduled", "rescheduled"]),
        ).order_by(Appointment.appointment_date).limit(10).all()

    reminders = []
    for appt in appointments:
        doctor = db.query(Doctor).filter(Doctor.id == appt.doctor_id).first()
        appt_date = datetime.strptime(appt.appointment_date, "%Y-%m-%d")
        days_until = (appt_date.date() - datetime.now().date()).days

        reminders.append({
            "id": appt.id,
            "doctor_name": doctor.user.full_name if doctor else "",
            "specialization": doctor.specialization if doctor else "",
            "date": appt.appointment_date,
            "time": appt.appointment_time,
            "days_until": days_until,
            "urgency": "high" if days_until <= 1 else "medium" if days_until <= 3 else "low",
            "reason": appt.reason,
        })

    return {"reminders": reminders}


@router.get("/notifications")
def get_notifications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get user notifications."""
    from models.health_alert import Notification
    notifs = db.query(Notification).filter(
        Notification.user_id == current_user.id
    ).order_by(Notification.created_at.desc()).limit(30).all()

    return {
        "notifications": [
            {
                "id": n.id,
                "type": n.notification_type,
                "title": n.title,
                "message": n.message,
                "is_read": n.is_read,
                "created_at": str(n.created_at),
            }
            for n in notifs
        ],
        "unread_count": sum(1 for n in notifs if not n.is_read),
    }


@router.put("/notifications/{notif_id}/read")
def mark_notification_read(notif_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Mark notification as read."""
    from models.health_alert import Notification
    notif = db.query(Notification).filter(
        Notification.id == notif_id,
        Notification.user_id == current_user.id
    ).first()
    if notif:
        notif.is_read = True
        db.commit()
    return {"message": "Notification marked as read"}
