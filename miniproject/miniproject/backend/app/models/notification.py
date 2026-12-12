from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.session import Base

class UserEmailSetting(Base):
    """
    Stores individual user's verified recipient email address and notification preferences.
    """
    __tablename__ = "user_email_settings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    email = Column(String(255), nullable=True)
    is_verified = Column(Boolean, default=False)
    verification_code = Column(String(10), nullable=True)
    verification_token = Column(String(100), nullable=True)
    verification_expires_at = Column(DateTime, nullable=True)
    
    # Notification preferences
    notify_timetable_changes = Column(Boolean, default=True)
    notify_leave_updates = Column(Boolean, default=True)
    notify_substitutions = Column(Boolean, default=True)
    notify_announcements = Column(Boolean, default=True)
    notify_conflict_alerts = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", backref="email_setting")


class NotificationLog(Base):
    """
    Audit log of all sent, simulated, or queued email notifications.
    Ensures idempotency, tracks delivery outcomes and failure diagnostics.
    """
    __tablename__ = "notification_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    recipient_email = Column(String(255), nullable=False)
    event_type = Column(String(100), nullable=False)  # e.g., VERIFICATION, LEAVE_SUBMITTED, LEAVE_APPROVED, LEAVE_REJECTED, REPLACEMENT_ASSIGNED, TIMETABLE_PUBLISHED, CONFLICT_ALERT
    subject = Column(String(255), nullable=False)
    body = Column(Text, nullable=False)
    status = Column(String(50), default="SENT")  # SENT, SIMULATED, FAILED, SKIPPED_UNVERIFIED, SKIPPED_PREFERENCE
    error_message = Column(Text, nullable=True)
    idempotency_key = Column(String(150), nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User")
