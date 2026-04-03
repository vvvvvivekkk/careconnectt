"""
Reports Router — Medical report upload, analysis, trends, predictions
"""
import os
import uuid
import json
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional
from database import get_db
from security import get_current_user
from models.user import User
from models.medical_report import MedicalReport
from services.ml_predictor import extract_metrics_from_text, analyze_report, predict_health_risks, analyze_trends
from config import REPORT_UPLOAD_DIR

router = APIRouter(prefix="/api/reports", tags=["Medical Reports"])


@router.post("/upload")
async def upload_report(
    file: UploadFile = File(...),
    report_type: str = Form(default="general"),
    report_date: str = Form(default=""),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload a medical report for analysis."""
    # Save file
    file_ext = file.filename.split(".")[-1] if "." in file.filename else "pdf"
    filename = f"{uuid.uuid4().hex}.{file_ext}"
    file_path = os.path.join(str(REPORT_UPLOAD_DIR), filename)

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    # Extract metrics (simulated for demo)
    extracted = extract_metrics_from_text("")
    analysis = analyze_report(extracted)

    report = MedicalReport(
        user_id=current_user.id,
        file_name=file.filename,
        file_path=file_path,
        report_type=report_type,
        report_date=report_date,
        extracted_data=json.dumps(extracted),
        analysis_result=json.dumps(analysis),
        status="analyzed",
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return {
        "id": report.id,
        "file_name": file.filename,
        "report_type": report_type,
        "status": "analyzed",
        "extracted_data": extracted,
        "analysis": analysis,
        "message": "Report uploaded and analyzed successfully",
    }


@router.get("")
def list_reports(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get all user's reports."""
    reports = db.query(MedicalReport).filter(
        MedicalReport.user_id == current_user.id
    ).order_by(MedicalReport.uploaded_at.desc()).all()

    return {
        "reports": [
            {
                "id": r.id,
                "file_name": r.file_name,
                "report_type": r.report_type,
                "report_date": r.report_date,
                "status": r.status,
                "uploaded_at": str(r.uploaded_at),
                "has_analysis": r.status == "analyzed",
            }
            for r in reports
        ],
        "total": len(reports),
    }


@router.get("/{report_id}")
def get_report(report_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get detailed report with analysis."""
    report = db.query(MedicalReport).filter(
        MedicalReport.id == report_id,
        MedicalReport.user_id == current_user.id
    ).first()

    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    return {
        "id": report.id,
        "file_name": report.file_name,
        "report_type": report.report_type,
        "report_date": report.report_date,
        "status": report.status,
        "extracted_data": json.loads(report.extracted_data or "{}"),
        "analysis": json.loads(report.analysis_result or "{}"),
        "risk_predictions": json.loads(report.risk_predictions or "{}"),
        "uploaded_at": str(report.uploaded_at),
    }


@router.get("/analysis/trends")
def get_trends(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get health metric trends over time."""
    reports = db.query(MedicalReport).filter(
        MedicalReport.user_id == current_user.id,
        MedicalReport.status == "analyzed"
    ).order_by(MedicalReport.uploaded_at).all()

    trends = analyze_trends(reports)
    return trends


@router.get("/analysis/predictions")
def get_predictions(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get health risk predictions based on report history."""
    reports = db.query(MedicalReport).filter(
        MedicalReport.user_id == current_user.id,
        MedicalReport.status == "analyzed"
    ).all()

    predictions = predict_health_risks(reports)
    return predictions
