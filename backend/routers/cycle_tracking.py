"""
Cycle Tracking Router — Period logging, predictions, analysis, reminders
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from database import get_db
from security import get_current_user
from models.user import User
from models.cycle_tracking import CycleEntry, CyclePrediction
from services.cycle_predictor import (
    predict_next_cycles,
    analyze_irregularities,
    get_upcoming_reminders,
    calculate_average_cycle_length,
)

router = APIRouter(prefix="/api/cycles", tags=["Cycle Tracking"])


class CycleEntryCreate(BaseModel):
    period_start: str  # YYYY-MM-DD
    period_end: Optional[str] = ""
    flow_intensity: Optional[str] = "medium"
    symptoms: Optional[str] = "[]"
    mood: Optional[str] = ""
    notes: Optional[str] = ""


class CycleEntryUpdate(BaseModel):
    period_end: Optional[str] = None
    flow_intensity: Optional[str] = None
    symptoms: Optional[str] = None
    mood: Optional[str] = None
    notes: Optional[str] = None


@router.post("")
def log_cycle(req: CycleEntryCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Log a new cycle entry."""
    # Get previous entries to calculate cycle length
    entries = db.query(CycleEntry).filter(
        CycleEntry.user_id == current_user.id
    ).order_by(CycleEntry.period_start.desc()).all()

    cycle_length = 28
    if entries:
        all_entries = list(entries)
        # Temporarily create a mock entry for calculation
        cycle_length = calculate_average_cycle_length(all_entries) if len(all_entries) >= 2 else 28

    entry = CycleEntry(
        user_id=current_user.id,
        period_start=req.period_start,
        period_end=req.period_end or "",
        cycle_length=cycle_length,
        flow_intensity=req.flow_intensity or "medium",
        symptoms=req.symptoms or "[]",
        mood=req.mood or "",
        notes=req.notes or "",
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)

    return {
        "message": "Cycle entry logged",
        "id": entry.id,
        "cycle_length": cycle_length,
    }


@router.get("")
def get_cycles(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get cycle history."""
    entries = db.query(CycleEntry).filter(
        CycleEntry.user_id == current_user.id
    ).order_by(CycleEntry.period_start.desc()).all()

    return {
        "entries": [
            {
                "id": e.id,
                "period_start": e.period_start,
                "period_end": e.period_end,
                "cycle_length": e.cycle_length,
                "period_length": e.period_length,
                "flow_intensity": e.flow_intensity,
                "symptoms": e.symptoms,
                "mood": e.mood,
                "notes": e.notes,
                "created_at": str(e.created_at),
            }
            for e in entries
        ],
        "total": len(entries),
    }


@router.put("/{entry_id}")
def update_cycle(entry_id: int, req: CycleEntryUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Update a cycle entry."""
    entry = db.query(CycleEntry).filter(
        CycleEntry.id == entry_id,
        CycleEntry.user_id == current_user.id
    ).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Cycle entry not found")

    for field, value in req.dict(exclude_none=True).items():
        setattr(entry, field, value)
    db.commit()
    return {"message": "Cycle entry updated"}


@router.get("/predictions")
def get_predictions(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get predicted cycle dates."""
    entries = db.query(CycleEntry).filter(
        CycleEntry.user_id == current_user.id
    ).order_by(CycleEntry.period_start).all()

    predictions = predict_next_cycles(entries, num_predictions=3)
    return {"predictions": predictions, "based_on_entries": len(entries)}


@router.get("/analysis")
def get_analysis(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get irregularity analysis."""
    entries = db.query(CycleEntry).filter(
        CycleEntry.user_id == current_user.id
    ).order_by(CycleEntry.period_start).all()

    analysis = analyze_irregularities(entries)
    return analysis


@router.get("/reminders")
def get_reminders(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get upcoming period/ovulation reminders."""
    entries = db.query(CycleEntry).filter(
        CycleEntry.user_id == current_user.id
    ).order_by(CycleEntry.period_start).all()

    reminders = get_upcoming_reminders(entries)
    return {"reminders": reminders}
