from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from app.database.session import get_db
from app.models.user import User
from app.services.auth_service import get_current_user
from app.services.chatbot_service import ChatbotService

router = APIRouter(prefix="/chatbot", tags=["Role-Based Intelligent Chatbot"])

class ChatMessageRequest(BaseModel):
    message: str
    confirmation_action: Optional[str] = None

class ChatMessageResponse(BaseModel):
    response: str
    intent: Optional[str] = None
    cards: Optional[List[Dict[str, Any]]] = None
    quick_replies: Optional[List[str]] = None
    requires_confirmation: Optional[bool] = False
    pending_action: Optional[str] = None

@router.post("/message", response_model=ChatMessageResponse)
def send_chat_message(
    payload: ChatMessageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not payload.message.strip() and not payload.confirmation_action:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    result = ChatbotService.process_message(
        db=db,
        user=current_user,
        message=payload.message,
        confirmation_action=payload.confirmation_action
    )
    return ChatMessageResponse(**result)

@router.get("/suggestions")
def get_chat_suggestions(
    current_user: User = Depends(get_current_user)
):
    role = (current_user.role or "student").lower()
    if role == "admin":
        return {
            "role": "admin",
            "welcome": f"Hello {current_user.full_name}, I am your Admin AI Assistant. How can I help you manage the timetable and faculty assignments today?",
            "suggestions": [
                "Timetable Status",
                "Check Conflicts",
                "Pending Faculty Leaves",
                "Email Delivery Status",
                "Generate Timetable"
            ]
        }
    elif role == "faculty":
        return {
            "role": "faculty",
            "welcome": f"Welcome Dr./Prof. {current_user.full_name}. I can display your daily classes, manage leave requests, and find substitute coverage.",
            "suggestions": [
                "Today's Timetable",
                "Weekly Timetable",
                "Apply for Leave",
                "Check Leave Status",
                "Download Timetable"
            ]
        }
    else:
        return {
            "role": "student",
            "welcome": f"Hi {current_user.full_name}! Check your classes, classroom locations, and teachers for today and the upcoming week.",
            "suggestions": [
                "Today's Timetable",
                "Weekly Timetable",
                "My Subjects & Teachers",
                "Download Timetable",
                "Notification Settings"
            ]
        }
