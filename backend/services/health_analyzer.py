"""
Health Analyzer — Generates personalized health tips based on environment + conditions
"""
import json
from typing import List


# Health condition to environmental risk mappings
CONDITION_RISK_MAP = {
    "asthma": {
        "triggers": ["high_aqi", "high_humidity", "pollen"],
        "tips": [
            "Air quality is poor today. Keep your inhaler handy and avoid outdoor activities.",
            "High humidity can trigger asthma symptoms. Stay in air-conditioned environments.",
            "Pollen levels are elevated. Consider wearing a mask if going outdoors.",
            "Use air purifiers indoors and keep windows closed today.",
        ],
        "alert_threshold": {"air_quality_index": 100, "humidity": 75},
    },
    "diabetes": {
        "triggers": ["extreme_temp", "high_humidity"],
        "tips": [
            "Extreme temperatures can affect blood sugar levels. Monitor more frequently today.",
            "Stay hydrated — dehydration in hot weather can concentrate blood sugar.",
            "Heat can affect how your body uses insulin. Adjust activity levels accordingly.",
            "Store insulin properly — extreme temperatures can reduce its effectiveness.",
        ],
        "alert_threshold": {"temperature": 38, "humidity": 80},
    },
    "heart_disease": {
        "triggers": ["extreme_temp", "high_aqi", "high_pressure"],
        "tips": [
            "Cold weather increases heart attack risk. Dress warmly and avoid sudden exertion.",
            "High temperatures strain the heart. Avoid strenuous activities during peak heat.",
            "Poor air quality affects cardiovascular health. Limit outdoor exercise today.",
            "Stay hydrated and take breaks during physical activity.",
        ],
        "alert_threshold": {"temperature": 35, "air_quality_index": 120},
    },
    "allergies": {
        "triggers": ["pollen", "high_humidity", "wind"],
        "tips": [
            "Pollen count is high. Take antihistamines before going outside.",
            "Windy conditions spread allergens. Keep windows closed and use HEPA filters.",
            "Shower after spending time outdoors to remove pollen from skin and hair.",
            "Track your specific triggers and plan outdoor activities accordingly.",
        ],
        "alert_threshold": {"humidity": 70},
    },
    "hypertension": {
        "triggers": ["extreme_temp", "high_pressure"],
        "tips": [
            "Cold weather can raise blood pressure. Monitor your BP more frequently.",
            "Stay active but avoid overexertion in extreme weather conditions.",
            "Reduce salt intake during hot weather when you're also sweating more.",
            "Keep stress levels down — weather changes can cause mood fluctuations.",
        ],
        "alert_threshold": {"temperature": 35},
    },
    "respiratory": {
        "triggers": ["high_aqi", "high_humidity", "cold_temp"],
        "tips": [
            "Air quality is concerning. Wear an N95 mask if you must go outside.",
            "Cold air can irritate airways. Cover your nose and mouth with a scarf.",
            "High humidity promotes mold growth — check indoor humidity levels.",
            "Practice breathing exercises to strengthen your respiratory system.",
        ],
        "alert_threshold": {"air_quality_index": 100, "humidity": 80},
    },
}

# General health tips based on environmental conditions
GENERAL_TIPS = {
    "high_uv": [
        "UV index is high today. Apply SPF 30+ sunscreen before going outside.",
        "Wear sunglasses and a wide-brimmed hat for UV protection.",
        "Seek shade during peak sun hours (10 AM - 4 PM).",
    ],
    "high_temp": [
        "Stay hydrated! Drink at least 8-10 glasses of water today.",
        "Avoid heavy meals in extreme heat. Opt for light, cooling foods.",
        "Wear loose, light-colored clothing to stay cool.",
    ],
    "low_temp": [
        "Layer up! Cold weather increases risk of hypothermia.",
        "Warm up properly before exercising in cold weather.",
        "Eat warm, nutritious foods to maintain body temperature.",
    ],
    "poor_aqi": [
        "Air quality is poor. Limit time spent outdoors if possible.",
        "Use an air purifier indoors to maintain clean air.",
        "Avoid exercising near high-traffic areas.",
    ],
    "high_humidity": [
        "High humidity can cause heat exhaustion. Stay in cool environments.",
        "Drink electrolyte-rich fluids to prevent dehydration.",
        "Watch for signs of heat stroke: dizziness, rapid heartbeat, nausea.",
    ],
}


def get_general_tips(env_data: dict) -> List[dict]:
    """Generate general health tips based on current environment."""
    tips = []

    if env_data.get("uv_index", 0) >= 6:
        for tip in GENERAL_TIPS["high_uv"]:
            tips.append({"category": "UV Protection", "icon": "☀️", "tip": tip, "severity": "warning"})

    if env_data.get("temperature", 25) >= 35:
        for tip in GENERAL_TIPS["high_temp"]:
            tips.append({"category": "Heat Safety", "icon": "🌡️", "tip": tip, "severity": "warning"})

    if env_data.get("temperature", 25) <= 10:
        for tip in GENERAL_TIPS["low_temp"]:
            tips.append({"category": "Cold Weather", "icon": "❄️", "tip": tip, "severity": "info"})

    if env_data.get("air_quality_index", 50) >= 100:
        for tip in GENERAL_TIPS["poor_aqi"]:
            tips.append({"category": "Air Quality", "icon": "😷", "tip": tip, "severity": "warning"})

    if env_data.get("humidity", 50) >= 75:
        for tip in GENERAL_TIPS["high_humidity"]:
            tips.append({"category": "Humidity", "icon": "💧", "tip": tip, "severity": "info"})

    # Always provide some wellness tips
    if not tips:
        tips = [
            {"category": "Wellness", "icon": "💚", "tip": "Great weather for outdoor activities! Aim for 30 mins of exercise.", "severity": "info"},
            {"category": "Hydration", "icon": "💧", "tip": "Remember to drink water regularly throughout the day.", "severity": "info"},
            {"category": "Nutrition", "icon": "🥗", "tip": "Include plenty of fruits and vegetables in your meals today.", "severity": "info"},
        ]

    return tips


def get_personalized_tips(env_data: dict, medical_conditions: str) -> List[dict]:
    """Generate personalized tips based on user conditions + environment."""
    tips = []
    try:
        conditions = json.loads(medical_conditions) if medical_conditions else []
    except (json.JSONDecodeError, TypeError):
        conditions = []

    for condition in conditions:
        condition_lower = condition.lower().strip()
        for key, mapping in CONDITION_RISK_MAP.items():
            if key in condition_lower or condition_lower in key:
                # Check thresholds
                should_alert = False
                for metric, threshold in mapping["alert_threshold"].items():
                    if env_data.get(metric, 0) >= threshold:
                        should_alert = True
                        break

                if should_alert:
                    for tip in mapping["tips"][:2]:  # Top 2 tips
                        tips.append({
                            "category": f"{condition} Alert",
                            "icon": "⚠️",
                            "tip": tip,
                            "severity": "critical",
                            "condition": condition,
                        })
                else:
                    tips.append({
                        "category": f"{condition} Update",
                        "icon": "ℹ️",
                        "tip": mapping["tips"][0],
                        "severity": "info",
                        "condition": condition,
                    })

    return tips


def should_send_alert(env_data: dict, medical_conditions: str) -> List[dict]:
    """Check if any condition requires a real-time alert."""
    alerts = []
    try:
        conditions = json.loads(medical_conditions) if medical_conditions else []
    except (json.JSONDecodeError, TypeError):
        conditions = []

    aqi = env_data.get("air_quality_index", 50)
    temp = env_data.get("temperature", 25)
    humidity = env_data.get("humidity", 50)

    # Critical environmental alerts
    if aqi >= 200:
        alerts.append({
            "type": "air_quality",
            "title": "⚠️ Hazardous Air Quality",
            "message": f"AQI is {aqi} — Stay indoors and use air purifiers.",
            "severity": "critical",
        })

    if temp >= 42:
        alerts.append({
            "type": "weather",
            "title": "🌡️ Extreme Heat Warning",
            "message": f"Temperature is {temp}°C — Risk of heat stroke. Stay hydrated and indoors.",
            "severity": "critical",
        })

    # Condition-specific alerts
    for condition in conditions:
        condition_lower = condition.lower()
        if "asthma" in condition_lower and aqi >= 100:
            alerts.append({
                "type": "health_tip",
                "title": "🫁 Asthma Alert",
                "message": f"AQI ({aqi}) may trigger symptoms. Keep your inhaler accessible.",
                "severity": "warning",
            })
        if "heart" in condition_lower and temp >= 35:
            alerts.append({
                "type": "health_tip",
                "title": "❤️ Heart Health Alert",
                "message": f"High temperature ({temp}°C) can strain your cardiovascular system.",
                "severity": "warning",
            })

    return alerts
