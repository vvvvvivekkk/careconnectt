"""
Auth Router — Registration, Login, Profile Management
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from database import get_db
from security import hash_password, verify_password, create_access_token, get_current_user
from models.user import User, Doctor

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


# --- Schemas ---
class RegisterRequest(BaseModel):
    email: str
    password: str
    full_name: str
    role: str = "patient"
    phone: Optional[str] = ""
    date_of_birth: Optional[str] = ""
    gender: Optional[str] = ""
    medical_conditions: Optional[str] = "[]"
    allergies: Optional[str] = "[]"
    location: Optional[str] = ""
    # Doctor-specific fields
    specialization: Optional[str] = ""
    qualification: Optional[str] = ""
    experience_years: Optional[int] = 0
    consultation_fee: Optional[float] = 0.0
    bio: Optional[str] = ""
    hospital: Optional[str] = ""


class LoginRequest(BaseModel):
    email: str
    password: str


class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    medical_conditions: Optional[str] = None
    allergies: Optional[str] = None
    location: Optional[str] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


# --- Routes ---
@router.post("/register", response_model=TokenResponse)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    # Check if email exists
    existing = db.query(User).filter(User.email == req.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Create user
    user = User(
        email=req.email,
        password_hash=hash_password(req.password),
        full_name=req.full_name,
        role=req.role,
        phone=req.phone or "",
        date_of_birth=req.date_of_birth or "",
        gender=req.gender or "",
        medical_conditions=req.medical_conditions or "[]",
        allergies=req.allergies or "[]",
        location=req.location or "",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # If doctor, create doctor profile
    if req.role == "doctor" and req.specialization:
        doctor = Doctor(
            user_id=user.id,
            specialization=req.specialization,
            qualification=req.qualification or "",
            experience_years=req.experience_years or 0,
            consultation_fee=req.consultation_fee or 500.0,
            bio=req.bio or "",
            hospital=req.hospital or "",
        )
        db.add(doctor)
        db.commit()

    token = create_access_token({"sub": str(user.id), "role": user.role})
    return TokenResponse(
        access_token=token,
        user={
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
        }
    )


@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is deactivated")

    token = create_access_token({"sub": str(user.id), "role": user.role})
    return TokenResponse(
        access_token=token,
        user={
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
        }
    )


@router.get("/profile")
def get_profile(current_user: User = Depends(get_current_user)):
    profile = {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role,
        "phone": current_user.phone,
        "date_of_birth": current_user.date_of_birth,
        "gender": current_user.gender,
        "medical_conditions": current_user.medical_conditions,
        "allergies": current_user.allergies,
        "location": current_user.location,
        "created_at": str(current_user.created_at),
    }
    if current_user.role == "doctor" and current_user.doctor_profile:
        doc = current_user.doctor_profile
        profile["doctor_profile"] = {
            "specialization": doc.specialization,
            "qualification": doc.qualification,
            "experience_years": doc.experience_years,
            "consultation_fee": doc.consultation_fee,
            "rating": doc.rating,
            "bio": doc.bio,
            "hospital": doc.hospital,
        }
    return profile


@router.put("/profile")
def update_profile(update: ProfileUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    for field, value in update.dict(exclude_none=True).items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return {"message": "Profile updated", "user": {"id": current_user.id, "full_name": current_user.full_name}}
