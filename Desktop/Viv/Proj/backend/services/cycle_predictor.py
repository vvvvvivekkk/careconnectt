"""
Cycle Predictor — Predicts menstrual cycle dates and analyzes irregularities
"""
from datetime import datetime, timedelta
from typing import List, Optional


def calculate_average_cycle_length(cycle_entries: list) -> int:
    """Calculate average cycle length from historical data."""
    if len(cycle_entries) < 2:
        return 28  # Default
    
    lengths = []
    sorted_entries = sorted(cycle_entries, key=lambda x: x.period_start)
    for i in range(1, len(sorted_entries)):
        start_current = datetime.strptime(sorted_entries[i].period_start, "%Y-%m-%d")
        start_prev = datetime.strptime(sorted_entries[i - 1].period_start, "%Y-%m-%d")
        diff = (start_current - start_prev).days
        if 15 <= diff <= 60:  # Filter outliers
            lengths.append(diff)
    
    return round(sum(lengths) / len(lengths)) if lengths else 28


def calculate_average_period_length(cycle_entries: list) -> int:
    """Calculate average period duration."""
    durations = []
    for entry in cycle_entries:
        if entry.period_start and entry.period_end:
            start = datetime.strptime(entry.period_start, "%Y-%m-%d")
            end = datetime.strptime(entry.period_end, "%Y-%m-%d")
            diff = (end - start).days
            if 1 <= diff <= 14:
                durations.append(diff)
    return round(sum(durations) / len(durations)) if durations else 5


def predict_next_cycles(cycle_entries: list, num_predictions: int = 3) -> List[dict]:
    """Predict next N cycle start dates."""
    if not cycle_entries:
        return []
    
    avg_cycle = calculate_average_cycle_length(cycle_entries)
    avg_period = calculate_average_period_length(cycle_entries)
    
    sorted_entries = sorted(cycle_entries, key=lambda x: x.period_start, reverse=True)
    last_start = datetime.strptime(sorted_entries[0].period_start, "%Y-%m-%d")
    
    predictions = []
    # Calculate confidence based on data points
    base_confidence = min(0.95, 0.6 + (len(cycle_entries) * 0.05))
    
    for i in range(1, num_predictions + 1):
        predicted_start = last_start + timedelta(days=avg_cycle * i)
        predicted_end = predicted_start + timedelta(days=avg_period)
        predicted_ovulation = predicted_start + timedelta(days=avg_cycle * i - 14)
        
        # Confidence decreases for predictions further out
        confidence = max(0.3, base_confidence - (i * 0.1))
        
        predictions.append({
            "predicted_start": predicted_start.strftime("%Y-%m-%d"),
            "predicted_end": predicted_end.strftime("%Y-%m-%d"),
            "predicted_ovulation": predicted_ovulation.strftime("%Y-%m-%d"),
            "cycle_day": (datetime.now() - last_start).days % avg_cycle + 1,
            "cycle_length": avg_cycle,
            "confidence": round(confidence, 2),
        })
    
    return predictions


def analyze_irregularities(cycle_entries: list) -> dict:
    """Analyze cycle data for irregularities."""
    if len(cycle_entries) < 3:
        return {
            "status": "insufficient_data",
            "message": "Need at least 3 cycle records for analysis.",
            "irregularities": [],
            "insights": ["Log more cycles to get personalized analysis."],
        }
    
    avg_cycle = calculate_average_cycle_length(cycle_entries)
    sorted_entries = sorted(cycle_entries, key=lambda x: x.period_start)
    
    irregularities = []
    cycle_lengths = []
    
    for i in range(1, len(sorted_entries)):
        start = datetime.strptime(sorted_entries[i].period_start, "%Y-%m-%d")
        prev_start = datetime.strptime(sorted_entries[i - 1].period_start, "%Y-%m-%d")
        length = (start - prev_start).days
        cycle_lengths.append(length)
        
        deviation = abs(length - avg_cycle)
        if deviation > 7:
            irregularities.append({
                "date": sorted_entries[i].period_start,
                "cycle_length": length,
                "expected": avg_cycle,
                "deviation": deviation,
                "type": "delayed" if length > avg_cycle else "early",
            })
    
    # Analysis
    insights = []
    if not irregularities:
        insights.append("Your cycles are regular. Keep tracking for continued insights!")
    else:
        pct_irregular = len(irregularities) / len(cycle_lengths) * 100
        if pct_irregular > 50:
            insights.append("Your cycles show significant irregularity. Consider consulting a gynecologist.")
            insights.append("Possible causes: stress, hormonal changes, PCOS, thyroid issues, or lifestyle changes.")
        else:
            insights.append(f"Minor irregularities detected in {len(irregularities)} cycles.")
            insights.append("Occasional irregularity is normal. Factors include stress, diet, and exercise changes.")
    
    # Variability
    if cycle_lengths:
        min_len = min(cycle_lengths)
        max_len = max(cycle_lengths)
        insights.append(f"Your cycle length ranges from {min_len} to {max_len} days (avg: {avg_cycle} days).")
    
    return {
        "status": "regular" if not irregularities else "irregular",
        "average_cycle_length": avg_cycle,
        "total_cycles_analyzed": len(cycle_lengths),
        "irregular_cycles": len(irregularities),
        "irregularities": irregularities,
        "insights": insights,
        "cycle_lengths": cycle_lengths,
    }


def get_upcoming_reminders(cycle_entries: list) -> List[dict]:
    """Generate reminders for upcoming periods and ovulation."""
    predictions = predict_next_cycles(cycle_entries, num_predictions=2)
    reminders = []
    today = datetime.now().date()
    
    for pred in predictions:
        pred_start = datetime.strptime(pred["predicted_start"], "%Y-%m-%d").date()
        pred_ovulation = datetime.strptime(pred["predicted_ovulation"], "%Y-%m-%d").date()
        
        days_to_period = (pred_start - today).days
        days_to_ovulation = (pred_ovulation - today).days
        
        if 0 <= days_to_period <= 7:
            reminders.append({
                "type": "period",
                "title": "🩸 Period Coming Soon",
                "message": f"Your period is expected in {days_to_period} day(s) on {pred['predicted_start']}.",
                "date": pred["predicted_start"],
                "days_until": days_to_period,
                "urgency": "high" if days_to_period <= 2 else "medium",
            })
        
        if 0 <= days_to_ovulation <= 5:
            reminders.append({
                "type": "ovulation",
                "title": "🌸 Ovulation Window",
                "message": f"Your ovulation is predicted around {pred['predicted_ovulation']}.",
                "date": pred["predicted_ovulation"],
                "days_until": days_to_ovulation,
                "urgency": "medium",
            })
    
    return reminders
