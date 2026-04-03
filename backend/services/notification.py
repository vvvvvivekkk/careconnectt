"""
Notification Service — In-app notifications and reminders
"""
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models.health_alert import Notification


def create_notification(db: Session, user_id: int, notification_type: str, title: str, message: str, link: str = ""):
    """Create a new notification for a user."""
    notif = Notification(
        user_id=user_id,
        notification_type=notification_type,
        title=title,
        message=message,
        link=link,
    )
    db.add(notif)
    db.commit()
    db.refresh(notif)
    return notif


def get_unread_notifications(db: Session, user_id: int):
    """Get all unread notifications for a user."""
    return db.query(Notification).filter(
        Notification.user_id == user_id,
        Notification.is_read == False
    ).order_by(Notification.created_at.desc()).all()


def get_all_notifications(db: Session, user_id: int, limit: int = 50):
    """Get all notifications for a user."""
    return db.query(Notification).filter(
        Notification.user_id == user_id
    ).order_by(Notification.created_at.desc()).limit(limit).all()


def mark_as_read(db: Session, notification_id: int, user_id: int):
    """Mark a notification as read."""
    notif = db.query(Notification).filter(
        Notification.id == notification_id,
        Notification.user_id == user_id
    ).first()
    if notif:
        notif.is_read = True
        db.commit()
    return notif


def mark_all_as_read(db: Session, user_id: int):
    """Mark all notifications as read for a user."""
    db.query(Notification).filter(
        Notification.user_id == user_id,
        Notification.is_read == False
    ).update({"is_read": True})
    db.commit()


def check_appointment_reminders(db: Session):
    """Check for upcoming appointments and create reminders."""
    from models.appointment import Appointment
    from models.user import Doctor
    
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    today = datetime.now().strftime("%Y-%m-%d")
    
    upcoming = db.query(Appointment).filter(
        Appointment.appointment_date.in_([today, tomorrow]),
        Appointment.status == "scheduled",
        Appointment.reminder_sent == False,
    ).all()
    
    for appt in upcoming:
        doctor = db.query(Doctor).filter(Doctor.id == appt.doctor_id).first()
        doctor_name = doctor.user.full_name if doctor and doctor.user else "your doctor"
        
        # Notify patient
        create_notification(
            db, appt.patient_id, "appointment",
            "📅 Appointment Reminder",
            f"You have an appointment with Dr. {doctor_name} on {appt.appointment_date} at {appt.appointment_time}.",
            link="/appointments"
        )
        
        # Notify doctor
        if doctor:
            create_notification(
                db, doctor.user_id, "appointment",
                "📅 Upcoming Consultation",
                f"You have a consultation scheduled on {appt.appointment_date} at {appt.appointment_time}.",
                link="/appointments"
            )
        
        appt.reminder_sent = True
    
    db.commit()
    return len(upcoming)
