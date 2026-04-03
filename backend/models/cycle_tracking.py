"""
Cycle Tracking models
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Float, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class CycleEntry(Base):
    __tablename__ = "cycle_entries"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    period_start = Column(String(10), nullable=False)  # YYYY-MM-DD
    period_end = Column(String(10), default="")
    cycle_length = Column(Integer, default=28)
    period_length = Column(Integer, default=5)
    flow_intensity = Column(String(20), default="medium")  # light, medium, heavy
    symptoms = Column(Text, default="[]")  # JSON array
    mood = Column(String(50), default="")
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="cycle_entries")


class CyclePrediction(Base):
    __tablename__ = "cycle_predictions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    predicted_start = Column(String(10), nullable=False)
    predicted_end = Column(String(10), default="")
    predicted_ovulation = Column(String(10), default="")
    confidence_score = Column(Float, default=0.7)
    is_notified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
