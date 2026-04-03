"""
HealthSync — Main FastAPI Application
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from config import APP_NAME, APP_VERSION, CORS_ORIGINS
from database import init_db, SessionLocal
from routers import auth, health_tips, telemedicine, cycle_tracking, chatbot, reports, appointments

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="Comprehensive Healthcare Platform — Health Tips, Telemedicine, Cycle Tracking, AI Chatbot, Report Analysis & Appointments",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router)
app.include_router(health_tips.router)
app.include_router(telemedicine.router)
app.include_router(cycle_tracking.router)
app.include_router(chatbot.router)
app.include_router(reports.router)
app.include_router(appointments.router)

# Serve frontend
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
PAGES_DIR = os.path.join(FRONTEND_DIR, "pages")
if os.path.exists(FRONTEND_DIR):
    app.mount("/css", StaticFiles(directory=os.path.join(FRONTEND_DIR, "css")), name="css")
    app.mount("/js", StaticFiles(directory=os.path.join(FRONTEND_DIR, "js")), name="js")
    app.mount("/pages", StaticFiles(directory=os.path.join(FRONTEND_DIR, "pages")), name="pages")


@app.get("/")
def serve_index():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


# Clean URL routes — no .html needed
@app.get("/login")
def serve_login():
    return FileResponse(os.path.join(PAGES_DIR, "login.html"))

@app.get("/register")
def serve_register():
    return FileResponse(os.path.join(PAGES_DIR, "register.html"))

@app.get("/dashboard")
def serve_dashboard():
    return FileResponse(os.path.join(PAGES_DIR, "dashboard.html"))

@app.get("/health-tips")
def serve_health_tips():
    return FileResponse(os.path.join(PAGES_DIR, "health-tips.html"))

@app.get("/telemedicine")
def serve_telemedicine():
    return FileResponse(os.path.join(PAGES_DIR, "telemedicine.html"))

@app.get("/video-call")
def serve_video_call():
    return FileResponse(os.path.join(PAGES_DIR, "video-call.html"))

@app.get("/cycle-tracker")
def serve_cycle_tracker():
    return FileResponse(os.path.join(PAGES_DIR, "cycle-tracker.html"))

@app.get("/chatbot")
def serve_chatbot():
    return FileResponse(os.path.join(PAGES_DIR, "chatbot.html"))

@app.get("/reports")
def serve_reports():
    return FileResponse(os.path.join(PAGES_DIR, "reports.html"))

@app.get("/appointments")
def serve_appointments():
    return FileResponse(os.path.join(PAGES_DIR, "appointments.html"))


@app.get("/favicon.ico")
def favicon():
    return {"message": "no favicon"}


@app.on_event("startup")
def startup():
    init_db()
    seed_demo_data()


def seed_demo_data():
    """Seed database with demo doctors and sample data."""
    from models.user import User, Doctor
    from security import hash_password

    db = SessionLocal()
    try:
        # Check if already seeded
        if db.query(User).count() > 0:
            return

        # Create demo doctors
        demo_doctors = [
            {
                "email": "dr.sharma@healthsync.com", "name": "Dr. Priya Sharma",
                "specialization": "Cardiologist", "qualification": "MD, DM Cardiology",
                "experience": 15, "fee": 800, "hospital": "Apollo Hospital",
                "bio": "Senior cardiologist with 15 years of experience in interventional cardiology and heart failure management."
            },
            {
                "email": "dr.patel@healthsync.com", "name": "Dr. Rajesh Patel",
                "specialization": "Dermatologist", "qualification": "MD Dermatology",
                "experience": 10, "fee": 600, "hospital": "KIMS Hospital",
                "bio": "Expert in treating skin disorders, cosmetic dermatology, and laser treatments."
            },
            {
                "email": "dr.reddy@healthsync.com", "name": "Dr. Anitha Reddy",
                "specialization": "Gynecologist", "qualification": "MS OBG, Fellowship in Reproductive Medicine",
                "experience": 12, "fee": 700, "hospital": "Care Hospital",
                "bio": "Specialized in high-risk pregnancies, laparoscopic surgeries, and fertility treatments."
            },
            {
                "email": "dr.kumar@healthsync.com", "name": "Dr. Vikram Kumar",
                "specialization": "General Physician", "qualification": "MBBS, MD Internal Medicine",
                "experience": 8, "fee": 500, "hospital": "Yashoda Hospital",
                "bio": "General physician focused on preventive healthcare and chronic disease management."
            },
            {
                "email": "dr.mehta@healthsync.com", "name": "Dr. Sneha Mehta",
                "specialization": "Pulmonologist", "qualification": "MD Pulmonary Medicine",
                "experience": 9, "fee": 650, "hospital": "Continental Hospital",
                "bio": "Pulmonary specialist with expertise in asthma, COPD, and respiratory infections."
            },
            {
                "email": "dr.joshi@healthsync.com", "name": "Dr. Amit Joshi",
                "specialization": "Endocrinologist", "qualification": "MD, DM Endocrinology",
                "experience": 11, "fee": 750, "hospital": "Medicover Hospital",
                "bio": "Diabetes and thyroid specialist with a focus on metabolic disorders."
            },
            {
                "email": "dr.gupta@healthsync.com", "name": "Dr. Meera Gupta",
                "specialization": "Neurologist", "qualification": "MD, DM Neurology",
                "experience": 14, "fee": 850, "hospital": "NIMS Hospital",
                "bio": "Neurologist specializing in headaches, epilepsy, and neurodegenerative disorders."
            },
            {
                "email": "dr.nair@healthsync.com", "name": "Dr. Arjun Nair",
                "specialization": "Orthopedist", "qualification": "MS Orthopedics",
                "experience": 13, "fee": 700, "hospital": "Sunshine Hospital",
                "bio": "Orthopedic surgeon specializing in joint replacements and sports injuries."
            },
        ]

        for doc_data in demo_doctors:
            user = User(
                email=doc_data["email"],
                password_hash=hash_password("doctor123"),
                full_name=doc_data["name"],
                role="doctor",
                phone="+91-9876543210",
                gender="Female" if doc_data["name"].split(".")[1].strip().split(" ")[0] in ["Priya", "Anitha", "Sneha", "Meera"] else "Male",
                location="Hyderabad",
            )
            db.add(user)
            db.commit()
            db.refresh(user)

            doctor = Doctor(
                user_id=user.id,
                specialization=doc_data["specialization"],
                qualification=doc_data["qualification"],
                experience_years=doc_data["experience"],
                consultation_fee=doc_data["fee"],
                bio=doc_data["bio"],
                hospital=doc_data["hospital"],
                rating=round(4.0 + (doc_data["experience"] % 10) / 10, 1),
                total_reviews=doc_data["experience"] * 15,
            )
            db.add(doctor)

        # Create demo patient
        patient = User(
            email="patient@demo.com",
            password_hash=hash_password("patient123"),
            full_name="Demo Patient",
            role="patient",
            phone="+91-9876543211",
            date_of_birth="1995-06-15",
            gender="Female",
            medical_conditions='["Asthma", "Allergies"]',
            allergies='["Peanuts", "Dust"]',
            location="Hyderabad",
        )
        db.add(patient)
        db.commit()

        print(f"[OK] Seeded {len(demo_doctors)} doctors and 1 demo patient")

    except Exception as e:
        print(f"[WARN] Seed error: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
