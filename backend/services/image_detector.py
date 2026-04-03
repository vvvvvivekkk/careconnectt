"""
Image Detector — Symptom image analysis (rule-based demo)
"""
import random


# Skin condition knowledge base
SKIN_CONDITIONS = {
    "eczema": {
        "name": "Eczema (Atopic Dermatitis)",
        "description": "A condition that causes dry, itchy, and inflamed skin patches.",
        "symptoms": ["Red patches", "Itchy skin", "Dry, scaly areas", "Small bumps"],
        "recommended_tests": ["Patch test", "Blood test for IgE levels"],
        "specialist": "Dermatologist",
        "severity": "moderate",
        "home_care": ["Moisturize frequently", "Avoid harsh soaps", "Use lukewarm water for baths"],
    },
    "acne": {
        "name": "Acne Vulgaris",
        "description": "A common skin condition where pores become clogged with oil and dead skin cells.",
        "symptoms": ["Pimples", "Blackheads", "Whiteheads", "Cysts"],
        "recommended_tests": ["Hormonal panel", "Skin culture if severe"],
        "specialist": "Dermatologist",
        "severity": "mild",
        "home_care": ["Wash face twice daily", "Avoid touching face", "Use non-comedogenic products"],
    },
    "fungal_infection": {
        "name": "Fungal Skin Infection",
        "description": "Infections caused by fungi that affect the skin, hair, or nails.",
        "symptoms": ["Ring-shaped rash", "Itching", "Redness", "Peeling skin"],
        "recommended_tests": ["KOH test", "Fungal culture"],
        "specialist": "Dermatologist",
        "severity": "moderate",
        "home_care": ["Keep area dry", "Avoid sharing personal items", "Use antifungal cream"],
    },
    "psoriasis": {
        "name": "Psoriasis",
        "description": "An autoimmune condition that causes rapid skin cell buildup, forming scales and red patches.",
        "symptoms": ["Thick silvery scales", "Red patches", "Dry cracked skin", "Joint stiffness"],
        "recommended_tests": ["Skin biopsy", "Blood tests for autoimmune markers"],
        "specialist": "Dermatologist / Rheumatologist",
        "severity": "moderate",
        "home_care": ["Use medicated shampoos", "Apply prescribed topical creams", "Manage stress"],
    },
    "allergic_reaction": {
        "name": "Allergic Skin Reaction",
        "description": "An immune response to an allergen causing skin irritation.",
        "symptoms": ["Hives", "Swelling", "Redness", "Itching"],
        "recommended_tests": ["Allergy panel blood test", "Patch test"],
        "specialist": "Allergist / Dermatologist",
        "severity": "mild to severe",
        "home_care": ["Identify and avoid triggers", "Apply cool compresses", "Take antihistamines"],
    },
    "impetigo": {
        "name": "Impetigo",
        "description": "A highly contagious bacterial skin infection forming sores and blisters.",
        "symptoms": ["Red sores", "Oozing blisters", "Honey-colored crusts", "Itching"],
        "recommended_tests": ["Wound culture", "Blood test if widespread"],
        "specialist": "Dermatologist / General Physician",
        "severity": "moderate",
        "home_care": ["Keep sores clean", "Avoid scratching", "Wash hands frequently"],
    },
}


def analyze_image(image_path: str) -> dict:
    """
    Analyze a symptom image and return possible conditions.
    In production, this would use a trained CNN model.
    For demo, returns randomized but realistic results.
    """
    # Simulate image analysis
    conditions = list(SKIN_CONDITIONS.keys())
    # Pick 1-3 possible conditions
    num_results = random.randint(1, 3)
    selected = random.sample(conditions, num_results)
    
    results = []
    total_confidence = 0
    
    for i, condition_key in enumerate(selected):
        condition = SKIN_CONDITIONS[condition_key]
        # First result has highest confidence
        confidence = round(random.uniform(0.6, 0.95) - (i * 0.15), 2)
        confidence = max(0.2, confidence)
        total_confidence += confidence
        
        results.append({
            "condition": condition["name"],
            "confidence": confidence,
            "description": condition["description"],
            "symptoms": condition["symptoms"],
            "recommended_tests": condition["recommended_tests"],
            "specialist": condition["specialist"],
            "severity": condition["severity"],
            "home_care": condition["home_care"],
        })
    
    # Normalize confidence scores
    for result in results:
        result["confidence"] = round(result["confidence"] / total_confidence, 2)
    
    results.sort(key=lambda x: x["confidence"], reverse=True)
    
    return {
        "status": "analyzed",
        "results": results,
        "disclaimer": "This is an AI-assisted analysis and should NOT replace professional medical diagnosis. Please consult a qualified healthcare provider.",
        "recommended_action": f"Consider consulting a {results[0]['specialist']} for proper diagnosis.",
    }


# Health Q&A knowledge base for chatbot
HEALTH_QA = {
    "headache": {
        "response": "Headaches can be caused by stress, dehydration, lack of sleep, or eye strain. Try drinking water, resting in a dark room, and taking OTC pain relievers like ibuprofen. If headaches are frequent or severe, consult a neurologist.",
        "severity": "mild",
        "specialist": "Neurologist",
    },
    "fever": {
        "response": "Fever is usually a sign of infection. Rest, stay hydrated, and take acetaminophen or ibuprofen. If fever exceeds 103°F (39.4°C) or lasts more than 3 days, seek medical attention immediately.",
        "severity": "moderate",
        "specialist": "General Physician",
    },
    "cold": {
        "response": "Common cold symptoms include runny nose, sore throat, and sneezing. Rest, drink warm fluids, and use saline nasal spray. Most colds resolve within 7-10 days. See a doctor if symptoms worsen.",
        "severity": "mild",
        "specialist": "General Physician",
    },
    "cough": {
        "response": "Cough can be dry or productive. Drink warm water with honey, use a humidifier, and avoid irritants. If cough persists for more than 2 weeks or produces blood, consult a pulmonologist.",
        "severity": "mild",
        "specialist": "Pulmonologist",
    },
    "stomach": {
        "response": "Stomach issues like pain, bloating, or nausea can be caused by diet, stress, or infections. Try bland foods (BRAT diet), stay hydrated, and avoid spicy/fatty foods. Persistent pain needs gastroenterologist evaluation.",
        "severity": "moderate",
        "specialist": "Gastroenterologist",
    },
    "back pain": {
        "response": "Back pain is often due to poor posture, muscle strain, or prolonged sitting. Try gentle stretching, hot/cold therapy, and OTC pain relief. If pain radiates to legs or is accompanied by numbness, see an orthopedist.",
        "severity": "moderate",
        "specialist": "Orthopedist",
    },
    "anxiety": {
        "response": "Anxiety symptoms include restlessness, rapid heartbeat, and excessive worry. Practice deep breathing, regular exercise, and adequate sleep. If anxiety affects daily life, consult a psychiatrist or therapist.",
        "severity": "moderate",
        "specialist": "Psychiatrist / Psychologist",
    },
    "skin rash": {
        "response": "Skin rashes can be caused by allergies, infections, or autoimmune conditions. Keep the area clean and dry, avoid scratching, and try hydrocortisone cream. See a dermatologist for persistent or spreading rashes.",
        "severity": "mild",
        "specialist": "Dermatologist",
    },
    "diabetes": {
        "response": "Diabetes management includes monitoring blood sugar, maintaining a balanced diet, regular exercise, and medication adherence. Keep HbA1c below 7%. Regular checkups with an endocrinologist are essential.",
        "severity": "chronic",
        "specialist": "Endocrinologist",
    },
    "blood pressure": {
        "response": "Normal BP is below 120/80 mmHg. Reduce salt intake, exercise regularly, manage stress, and take medications as prescribed. Monitor BP at home and report significant changes to your cardiologist.",
        "severity": "chronic",
        "specialist": "Cardiologist",
    },
    "sleep": {
        "response": "Good sleep hygiene includes: fixed sleep schedule, dark cool room, no screens 1 hour before bed, avoid caffeine after 2 PM. If insomnia persists, consider consulting a sleep specialist.",
        "severity": "mild",
        "specialist": "Sleep Specialist",
    },
    "pregnancy": {
        "response": "During pregnancy, take prenatal vitamins, attend regular checkups, eat nutritious food, stay hydrated, and avoid alcohol and certain medications. Contact your OB-GYN for any concerns.",
        "severity": "info",
        "specialist": "Obstetrician / Gynecologist",
    },
    "covid": {
        "response": "COVID-19 symptoms include fever, cough, fatigue, and loss of taste/smell. Isolate, rest, stay hydrated, and monitor oxygen levels. Seek emergency care if you experience difficulty breathing or persistent chest pain.",
        "severity": "moderate",
        "specialist": "Pulmonologist / Infectious Disease Specialist",
    },
    "diet": {
        "response": "A balanced diet includes fruits, vegetables, whole grains, lean proteins, and healthy fats. Aim for 5 servings of fruits/vegetables daily. Limit processed foods, sugar, and excessive salt. Stay hydrated with 8+ glasses of water.",
        "severity": "info",
        "specialist": "Nutritionist / Dietician",
    },
    "exercise": {
        "response": "Adults should aim for 150 minutes of moderate aerobic activity weekly, plus strength training 2+ days. Start slow, warm up properly, and listen to your body. Consult a doctor before starting a new exercise program if you have health conditions.",
        "severity": "info",
        "specialist": "Sports Medicine Doctor",
    },
}


def get_chatbot_response(message: str) -> dict:
    """Generate a chatbot response based on the user's message."""
    message_lower = message.lower().strip()
    
    # Check for greetings
    greetings = ["hi", "hello", "hey", "good morning", "good evening"]
    if any(g in message_lower for g in greetings):
        return {
            "response": "Hello! 👋 I'm your HealthSync assistant. I can help you with health-related questions, symptom analysis, and more. What would you like to know?",
            "category": "greeting",
            "suggestions": ["Common cold remedies", "How to manage headaches", "Healthy diet tips"],
        }
    
    # Check for thanks
    if any(w in message_lower for w in ["thank", "thanks", "appreciate"]):
        return {
            "response": "You're welcome! 😊 Feel free to ask any other health-related questions. Stay healthy!",
            "category": "thanks",
            "suggestions": [],
        }
    
    # Match with knowledge base
    best_match = None
    best_score = 0
    
    for keyword, data in HEALTH_QA.items():
        words = keyword.split()
        score = sum(1 for w in words if w in message_lower)
        if score > best_score:
            best_score = score
            best_match = (keyword, data)
    
    if best_match and best_score > 0:
        keyword, data = best_match
        return {
            "response": data["response"],
            "category": keyword,
            "severity": data["severity"],
            "specialist": data["specialist"],
            "suggestions": [
                f"Find a {data['specialist']} near me",
                "Upload a symptom image for analysis",
                "Book an appointment",
            ],
        }
    
    # Default response
    return {
        "response": "I understand you have a health concern. While I can provide general information, I recommend consulting a healthcare professional for specific medical advice. Could you tell me more about your symptoms?",
        "category": "general",
        "suggestions": [
            "Tell me about headache relief",
            "How to manage stress",
            "Upload an image of your symptom",
        ],
    }
