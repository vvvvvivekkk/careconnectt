"""
ML Predictor — Medical report analysis and health risk prediction
"""
import json
import random
from typing import Dict, List


# Reference ranges for common medical metrics
REFERENCE_RANGES = {
    "hemoglobin": {"min": 12.0, "max": 17.5, "unit": "g/dL", "label": "Hemoglobin"},
    "blood_sugar_fasting": {"min": 70, "max": 100, "unit": "mg/dL", "label": "Fasting Blood Sugar"},
    "blood_sugar_pp": {"min": 70, "max": 140, "unit": "mg/dL", "label": "Post-Prandial Blood Sugar"},
    "hba1c": {"min": 4.0, "max": 5.6, "unit": "%", "label": "HbA1c"},
    "cholesterol_total": {"min": 0, "max": 200, "unit": "mg/dL", "label": "Total Cholesterol"},
    "cholesterol_hdl": {"min": 40, "max": 60, "unit": "mg/dL", "label": "HDL Cholesterol"},
    "cholesterol_ldl": {"min": 0, "max": 100, "unit": "mg/dL", "label": "LDL Cholesterol"},
    "triglycerides": {"min": 0, "max": 150, "unit": "mg/dL", "label": "Triglycerides"},
    "blood_pressure_systolic": {"min": 90, "max": 120, "unit": "mmHg", "label": "Systolic BP"},
    "blood_pressure_diastolic": {"min": 60, "max": 80, "unit": "mmHg", "label": "Diastolic BP"},
    "creatinine": {"min": 0.6, "max": 1.2, "unit": "mg/dL", "label": "Creatinine"},
    "bmi": {"min": 18.5, "max": 24.9, "unit": "kg/m²", "label": "BMI"},
    "wbc": {"min": 4000, "max": 11000, "unit": "/μL", "label": "White Blood Cells"},
    "rbc": {"min": 4.2, "max": 6.1, "unit": "million/μL", "label": "Red Blood Cells"},
    "platelet_count": {"min": 150000, "max": 400000, "unit": "/μL", "label": "Platelet Count"},
    "tsh": {"min": 0.4, "max": 4.0, "unit": "mIU/L", "label": "TSH"},
    "vitamin_d": {"min": 30, "max": 100, "unit": "ng/mL", "label": "Vitamin D"},
    "iron": {"min": 60, "max": 170, "unit": "μg/dL", "label": "Serum Iron"},
}


def extract_metrics_from_text(text: str) -> dict:
    """Extract key metrics from report text (simulated parser)."""
    # In production, use NLP/regex to extract from actual report text
    # For demo, generate realistic values
    extracted = {}
    metrics_to_extract = [
        "hemoglobin", "blood_sugar_fasting", "cholesterol_total",
        "cholesterol_hdl", "cholesterol_ldl", "triglycerides",
        "creatinine", "wbc", "platelet_count"
    ]
    
    for metric in metrics_to_extract:
        ref = REFERENCE_RANGES[metric]
        # Generate value within a realistic range (sometimes out of normal)
        mid = (ref["min"] + ref["max"]) / 2
        spread = (ref["max"] - ref["min"]) / 2
        value = round(mid + random.uniform(-spread * 1.3, spread * 1.3), 1)
        value = max(0, value)
        
        status = "normal"
        if value < ref["min"]:
            status = "low"
        elif value > ref["max"]:
            status = "high"
        
        extracted[metric] = {
            "value": value,
            "unit": ref["unit"],
            "label": ref["label"],
            "reference_range": f"{ref['min']} - {ref['max']}",
            "status": status,
        }
    
    return extracted


def analyze_report(extracted_data: dict) -> dict:
    """Analyze extracted metrics and provide insights."""
    findings = []
    risk_factors = []
    recommendations = []
    overall_status = "healthy"
    
    for metric, data in extracted_data.items():
        if data["status"] == "high":
            findings.append(f"⬆️ {data['label']} is elevated at {data['value']} {data['unit']} (normal: {data['reference_range']})")
            
            if metric in ["cholesterol_total", "cholesterol_ldl", "triglycerides"]:
                risk_factors.append("Cardiovascular disease")
                recommendations.append("Consider dietary changes: reduce saturated fats, increase fiber intake.")
            elif metric in ["blood_sugar_fasting", "hba1c"]:
                risk_factors.append("Diabetes / Pre-diabetes")
                recommendations.append("Monitor blood sugar regularly. Consult an endocrinologist.")
            elif metric == "creatinine":
                risk_factors.append("Kidney function concerns")
                recommendations.append("Stay hydrated and reduce protein-heavy diets. Follow up with a nephrologist.")
            elif metric == "wbc":
                risk_factors.append("Possible infection or inflammation")
                recommendations.append("If persistently elevated, further blood work is recommended.")
            
            overall_status = "attention_needed"
            
        elif data["status"] == "low":
            findings.append(f"⬇️ {data['label']} is low at {data['value']} {data['unit']} (normal: {data['reference_range']})")
            
            if metric == "hemoglobin":
                risk_factors.append("Anemia")
                recommendations.append("Increase iron-rich foods. Consider iron supplements after consulting your doctor.")
            elif metric in ["cholesterol_hdl"]:
                risk_factors.append("Low protective cholesterol")
                recommendations.append("Exercise regularly and include healthy fats (nuts, olive oil, avocados).")
            elif metric == "platelet_count":
                risk_factors.append("Low platelet count")
                recommendations.append("Avoid aspirin and NSAIDs. Consult a hematologist if symptoms persist.")
            
            overall_status = "attention_needed"
        else:
            findings.append(f"✅ {data['label']} is within normal range ({data['value']} {data['unit']})")
    
    # Remove duplicate risk factors
    risk_factors = list(set(risk_factors))
    recommendations = list(set(recommendations))
    
    if not risk_factors:
        recommendations.append("All values are within normal range. Continue with healthy lifestyle habits.")
    
    return {
        "overall_status": overall_status,
        "findings": findings,
        "risk_factors": risk_factors,
        "recommendations": recommendations,
        "metrics_analyzed": len(extracted_data),
        "abnormal_count": sum(1 for d in extracted_data.values() if d["status"] != "normal"),
    }


def predict_health_risks(reports: list) -> dict:
    """Predict future health risks based on report history (simulated ML)."""
    if not reports:
        return {"predictions": [], "message": "No reports available for prediction."}
    
    predictions = []
    
    # Analyze trends across reports
    risk_scores = {
        "cardiovascular": random.uniform(0.1, 0.4),
        "diabetes": random.uniform(0.05, 0.35),
        "kidney": random.uniform(0.02, 0.2),
        "anemia": random.uniform(0.05, 0.3),
        "thyroid": random.uniform(0.02, 0.15),
    }
    
    for condition, score in risk_scores.items():
        level = "low"
        if score > 0.3:
            level = "moderate"
        elif score > 0.5:
            level = "high"
        
        preventive_tips = {
            "cardiovascular": "Maintain healthy diet, exercise regularly, monitor cholesterol and BP.",
            "diabetes": "Control sugar intake, maintain healthy weight, get regular HbA1c tests.",
            "kidney": "Stay hydrated, limit salt intake, avoid excessive NSAID use.",
            "anemia": "Eat iron-rich foods, get B12 and folate levels checked.",
            "thyroid": "Get annual thyroid panel tests, watch for unexplained weight changes.",
        }
        
        predictions.append({
            "condition": condition.replace("_", " ").title(),
            "risk_score": round(score, 2),
            "risk_level": level,
            "prevention": preventive_tips.get(condition, ""),
            "confidence": round(random.uniform(0.7, 0.95), 2),
        })
    
    predictions.sort(key=lambda x: x["risk_score"], reverse=True)
    
    return {
        "predictions": predictions,
        "total_reports_analyzed": len(reports),
        "analysis_date": "2026-04-03",
        "recommendation": "These predictions are based on your medical history and should be discussed with your healthcare provider.",
    }


def analyze_trends(reports_data: List[dict]) -> dict:
    """Analyze health metric trends over time."""
    if len(reports_data) < 2:
        return {"message": "Need at least 2 reports for trend analysis.", "trends": []}
    
    trends = []
    metrics = ["hemoglobin", "blood_sugar_fasting", "cholesterol_total"]
    
    for metric in metrics:
        values = []
        for report in reports_data:
            try:
                data = json.loads(report.get("extracted_data", "{}")) if isinstance(report, dict) else json.loads(report.extracted_data or "{}")
                if metric in data:
                    values.append(data[metric]["value"])
            except (json.JSONDecodeError, KeyError, TypeError):
                continue
        
        if len(values) >= 2:
            direction = "improving" if values[-1] < values[0] else "worsening" if values[-1] > values[0] else "stable"
            ref = REFERENCE_RANGES.get(metric, {})
            trends.append({
                "metric": ref.get("label", metric),
                "values": values,
                "direction": direction,
                "latest": values[-1],
                "unit": ref.get("unit", ""),
            })
    
    return {"trends": trends, "reports_count": len(reports_data)}
