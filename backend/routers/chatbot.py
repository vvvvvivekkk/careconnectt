"""
Chatbot Router — Health Q&A + Image symptom analysis
"""
import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from security import get_current_user
from models.user import User
from models.health_alert import ChatMessage
from services.image_detector import get_chatbot_response, analyze_image
from config import IMAGE_UPLOAD_DIR

router = APIRouter(prefix="/api/chatbot", tags=["Chatbot & Image Detection"])


class MessageRequest(BaseModel):
    message: str


@router.post("/message")
def send_message(req: MessageRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Send a message to the chatbot and get a response."""
    # Save user message
    user_msg = ChatMessage(
        user_id=current_user.id,
        role="user",
        message=req.message,
    )
    db.add(user_msg)

    # Generate response
    response = get_chatbot_response(req.message)

    # Save bot response
    bot_msg = ChatMessage(
        user_id=current_user.id,
        role="bot",
        message=response["response"],
    )
    db.add(bot_msg)
    db.commit()

    return {
        "user_message": req.message,
        "bot_response": response["response"],
        "category": response.get("category", "general"),
        "severity": response.get("severity", "info"),
        "specialist": response.get("specialist", ""),
        "suggestions": response.get("suggestions", []),
    }


@router.post("/image")
async def analyze_symptom_image(
    file: UploadFile = File(...),
    description: str = Form(default=""),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload and analyze a symptom image."""
    # Validate file type
    allowed = ["image/jpeg", "image/png", "image/webp", "image/jpg"]
    if file.content_type not in allowed:
        raise HTTPException(status_code=400, detail="Only JPEG, PNG, and WebP images are allowed")

    # Save file
    file_ext = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    filename = f"{uuid.uuid4().hex}.{file_ext}"
    file_path = os.path.join(str(IMAGE_UPLOAD_DIR), filename)

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    # Analyze image
    analysis = analyze_image(file_path)

    # Save chat messages
    import json
    user_msg = ChatMessage(
        user_id=current_user.id,
        role="user",
        message=description or "Uploaded symptom image for analysis",
        image_path=file_path,
    )
    db.add(user_msg)

    bot_response = f"Based on the image analysis, the most likely condition is **{analysis['results'][0]['condition']}** " \
                   f"(confidence: {analysis['results'][0]['confidence']:.0%}). " \
                   f"{analysis['results'][0]['description']} " \
                   f"Recommended: Consult a {analysis['results'][0]['specialist']}."

    bot_msg = ChatMessage(
        user_id=current_user.id,
        role="bot",
        message=bot_response,
        image_analysis=json.dumps(analysis),
    )
    db.add(bot_msg)
    db.commit()

    return {
        "analysis": analysis,
        "bot_response": bot_response,
        "image_saved": filename,
    }


@router.get("/history")
def get_chat_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get chat history."""
    messages = db.query(ChatMessage).filter(
        ChatMessage.user_id == current_user.id
    ).order_by(ChatMessage.created_at).limit(100).all()

    return {
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "message": m.message,
                "image_path": m.image_path,
                "image_analysis": m.image_analysis,
                "created_at": str(m.created_at),
            }
            for m in messages
        ]
    }
