# HealthSync — Comprehensive Healthcare Platform

A full-stack AI-powered healthcare platform with 8 integrated modules and 40 functional requirements.

## Features

- 🏥 **Health Tips & Alerts** — Personalized tips based on environmental data + medical conditions
- 💻 **Telemedicine** — Video consultations with doctors via Jitsi Meet
- 🌸 **Cycle Tracking** — Period tracking, predictions, and irregularity analysis
- 🤖 **AI Chatbot** — Health Q&A + symptom image analysis
- 📊 **Medical Reports** — Upload, analyze, and predict health risks
- ⏰ **Appointments** — Schedule, reschedule, and get reminders
- 🔐 **Security** — JWT auth, role-based access, encrypted storage

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI (Python) |
| Database | SQLite + SQLAlchemy ORM |
| Frontend | HTML, CSS, JavaScript |
| Video | Jitsi Meet (embedded) |
| Auth | JWT + bcrypt |
| ML | Rule-based + scikit-learn (demo) |

## Quick Start

```bash
# 1. Install Python dependencies
cd backend
pip install -r requirements.txt

# 2. Start the server
python main.py

# 3. Open in browser
# → http://localhost:8000
```

## Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| Patient | patient@demo.com | patient123 |
| Doctor | dr.sharma@healthsync.com | doctor123 |

## API Documentation

Once running, visit: [http://localhost:8000/docs](http://localhost:8000/docs) for interactive Swagger UI.

## Project Structure

```
├── backend/
│   ├── main.py          # FastAPI app entry point
│   ├── config.py        # Configuration
│   ├── database.py      # SQLite + SQLAlchemy
│   ├── security.py      # JWT, bcrypt, RBAC
│   ├── models/          # SQLAlchemy ORM models
│   ├── routers/         # API route handlers
│   ├── services/        # Business logic & ML
│   └── requirements.txt
├── frontend/
│   ├── index.html       # Landing page
│   ├── css/             # Design system
│   ├── js/              # API client & utilities
│   └── pages/           # All application pages
└── README.md
```
