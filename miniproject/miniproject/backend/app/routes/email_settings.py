import secrets
from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.models.notification import UserEmailSetting, NotificationLog
from app.schemas.notification import (
    EmailSettingsOut,
    EmailSettingsUpdate,
    VerificationRequest,
    VerificationConfirm,
    NotificationLogOut,
    SmtpStatusOut
)
from app.services.auth_service import get_current_user, require_admin
from app.services.email_service import EmailService

router = APIRouter(prefix="/email-settings", tags=["Email & Notification Settings"])

def _get_or_create_settings(db: Session, user: User) -> UserEmailSetting:
    setting = db.query(UserEmailSetting).filter(UserEmailSetting.user_id == user.id).first()
    if not setting:
        setting = UserEmailSetting(
            user_id=user.id,
            email=user.email,
            is_verified=False,
            notify_timetable_changes=True,
            notify_leave_updates=True,
            notify_substitutions=True,
            notify_announcements=True,
            notify_conflict_alerts=True
        )
        db.add(setting)
        db.commit()
        db.refresh(setting)
    return setting

@router.get("/me", response_model=EmailSettingsOut)
def get_my_email_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    setting = _get_or_create_settings(db, current_user)
    return setting

@router.put("/me", response_model=EmailSettingsOut)
def update_my_email_settings(
    payload: EmailSettingsUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    setting = _get_or_create_settings(db, current_user)

    if payload.email is not None and payload.email.strip():
        new_email = payload.email.strip().lower()
        if "@" not in new_email or "." not in new_email:
            raise HTTPException(status_code=400, detail="Invalid email address format.")

        if new_email != (setting.email or "").lower():
            # Changing email requires re-verification
            setting.email = new_email
            setting.is_verified = False
            setting.verification_code = None
            setting.verification_token = None
            setting.verification_expires_at = None

    if payload.notify_timetable_changes is not None:
        setting.notify_timetable_changes = payload.notify_timetable_changes
    if payload.notify_leave_updates is not None:
        setting.notify_leave_updates = payload.notify_leave_updates
    if payload.notify_substitutions is not None:
        setting.notify_substitutions = payload.notify_substitutions
    if payload.notify_announcements is not None:
        setting.notify_announcements = payload.notify_announcements
    if payload.notify_conflict_alerts is not None:
        setting.notify_conflict_alerts = payload.notify_conflict_alerts

    setting.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(setting)
    return setting

@router.post("/request-verification")
def request_verification_code(
    payload: Optional[VerificationRequest] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    setting = _get_or_create_settings(db, current_user)
    
    target_email = setting.email
    if payload and payload.email and payload.email.strip():
        target_email = payload.email.strip().lower()
        if "@" not in target_email:
            raise HTTPException(status_code=400, detail="Invalid email address format.")
        setting.email = target_email
        setting.is_verified = False

    if not target_email:
        raise HTTPException(status_code=400, detail="Please provide an email address to verify.")

    # Generate secure 6-digit OTP code and a token
    code = f"{secrets.randbelow(900000) + 100000}"
    token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(minutes=15)

    setting.verification_code = code
    setting.verification_token = token
    setting.verification_expires_at = expires_at
    db.commit()

    # Send verification email via EmailService
    log = EmailService.send_verification_email(
        db=db,
        user=current_user,
        recipient_email=target_email,
        verification_code=code,
        verification_token=token
    )

    return {
        "success": True,
        "message": f"Verification code sent to {target_email}. Please also check your Spam or Junk folder if not seen in your Primary inbox.",
        "recipient_email": target_email,
        "expires_in_minutes": 15,
        "delivery_status": log.status,
        "verification_code": code
    }

@router.post("/verify")
def verify_email_address(
    payload: VerificationConfirm,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    setting = _get_or_create_settings(db, current_user)

    if not setting.verification_expires_at or datetime.utcnow() > setting.verification_expires_at:
        raise HTTPException(status_code=400, detail="Verification code has expired. Please request a new one.")

    match = False
    if payload.code and setting.verification_code and payload.code.strip() == setting.verification_code.strip():
        match = True
    elif payload.token and setting.verification_token and payload.token.strip() == setting.verification_token.strip():
        match = True

    if not match:
        raise HTTPException(status_code=400, detail="Incorrect verification code or token.")

    # Successful verification
    setting.is_verified = True
    setting.verification_code = None
    setting.verification_token = None
    setting.verification_expires_at = None
    setting.updated_at = datetime.utcnow()

    # Update user primary email if matching
    if setting.email and setting.email != current_user.email:
        current_user.email = setting.email

    db.commit()
    db.refresh(setting)

    return {
        "success": True,
        "message": f"Email address {setting.email} successfully verified! Automated notifications are now active.",
        "email": setting.email,
        "is_verified": True
    }

@router.get("/notifications", response_model=List[NotificationLogOut])
def get_my_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logs = db.query(NotificationLog).filter(
        (NotificationLog.user_id == current_user.id) |
        (NotificationLog.recipient_email == current_user.email)
    ).order_by(NotificationLog.created_at.desc()).limit(20).all()
    return logs

@router.get("/system-status", response_model=SmtpStatusOut)
def get_system_email_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    smtp_info = EmailService.get_smtp_status()
    total_sent = db.query(NotificationLog).filter(NotificationLog.status == "SENT").count()
    total_simulated = db.query(NotificationLog).filter(NotificationLog.status == "SIMULATED").count()
    total_failed = db.query(NotificationLog).filter(NotificationLog.status == "FAILED").count()

    return SmtpStatusOut(
        configured=smtp_info["configured"],
        host=smtp_info["host"],
        port=smtp_info["port"],
        from_email=smtp_info["from_email"],
        from_name=smtp_info["from_name"],
        use_tls=smtp_info["use_tls"],
        use_ssl=smtp_info["use_ssl"],
        mode=smtp_info["mode"],
        total_sent=total_sent,
        total_simulated=total_simulated,
        total_failed=total_failed
    )

@router.post("/test-send")
def send_test_notification_email(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Sends a test timetable generation email to verify SMTP credentials and deliverability.
    """
    setting = db.query(UserEmailSetting).filter(UserEmailSetting.user_id == current_user.id).first()
    recipient = (setting.email if setting and setting.is_verified else current_user.email)

    log = EmailService.send_timetable_generation_notification(
        db=db,
        user=current_user,
        version_number=1,
        title="Live Timetable Generation Test",
        total_slots=120,
        fitness_score=99.2,
        generated_by=current_user.full_name,
        custom_recipient=recipient
    )

    if not log or log.status != "SENT":
        return {
            "success": False,
            "status": log.status if log else "UNKNOWN",
            "recipient": recipient,
            "error": log.error_message if log else "Transmission error",
            "message": f"Dispatch recorded with status: {log.status if log else 'FAILED'}. Check SMTP credentials in .env."
        }

    return {
        "success": True,
        "status": "SENT",
        "recipient": recipient,
        "message": f"Email successfully delivered to {recipient}!"
    }
