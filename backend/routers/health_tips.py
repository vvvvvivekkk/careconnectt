"""
Health Tips Router — Environmental data, personalized tips, and alerts
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from security import get_current_user
from models.user import User
from models.health_alert import HealthAlert
from services.environment import get_environmental_data
from services.health_analyzer import get_general_tips, get_personalized_tips, should_send_alert
import json

router = APIRouter(prefix="/api/health", tags=["Health Tips & Alerts"])


@router.get("/environment")
async def get_environment(current_user: User = Depends(get_current_user)):
    """Get current environmental data for user's location."""
    location = current_user.location or "Hyderabad"
    data = await get_environmental_data(location)
    return data


@router.get("/tips")
async def get_health_tips(current_user: User = Depends(get_current_user)):
    """Get personalized health tips based on environment + conditions."""
    location = current_user.location or "Hyderabad"
    env_data = await get_environmental_data(location)

    general = get_general_tips(env_data)
    personalized = get_personalized_tips(env_data, current_user.medical_conditions)

    return {
        "environment": env_data,
        "general_tips": general,
        "personalized_tips": personalized,
        "total_tips": len(general) + len(personalized),
    }


@router.get("/alerts")
async def get_alerts(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get active health alerts for the user."""
    location = current_user.location or "Hyderabad"
    env_data = await get_environmental_data(location)

    # Check for new alerts
    new_alerts = should_send_alert(env_data, current_user.medical_conditions)

    # Save new alerts to DB
    for alert_data in new_alerts:
        alert = HealthAlert(
            user_id=current_user.id,
            alert_type=alert_data["type"],
            title=alert_data["title"],
            message=alert_data["message"],
            severity=alert_data["severity"],
            environmental_data=json.dumps(env_data),
        )
        db.add(alert)
    if new_alerts:
        db.commit()

    # Get all unread alerts
    alerts = db.query(HealthAlert).filter(
        HealthAlert.user_id == current_user.id,
        HealthAlert.is_read == False
    ).order_by(HealthAlert.created_at.desc()).limit(20).all()

    return {
        "alerts": [
            {
                "id": a.id,
                "type": a.alert_type,
                "title": a.title,
                "message": a.message,
                "severity": a.severity,
                "created_at": str(a.created_at),
                "is_read": a.is_read,
            }
            for a in alerts
        ],
        "new_alerts_count": len(new_alerts),
    }


@router.put("/alerts/{alert_id}/read")
def mark_alert_read(alert_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Mark a health alert as read."""
    alert = db.query(HealthAlert).filter(
        HealthAlert.id == alert_id,
        HealthAlert.user_id == current_user.id
    ).first()
    if alert:
        alert.is_read = True
        db.commit()
    return {"message": "Alert marked as read"}
