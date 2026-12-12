from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class EmailSettingsOut(BaseModel):
    user_id: int
    email: Optional[str] = None
    is_verified: bool = False
    notify_timetable_changes: bool = True
    notify_leave_updates: bool = True
    notify_substitutions: bool = True
    notify_announcements: bool = True
    notify_conflict_alerts: bool = True
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class EmailSettingsUpdate(BaseModel):
    email: Optional[str] = None
    notify_timetable_changes: Optional[bool] = None
    notify_leave_updates: Optional[bool] = None
    notify_substitutions: Optional[bool] = None
    notify_announcements: Optional[bool] = None
    notify_conflict_alerts: Optional[bool] = None

class VerificationRequest(BaseModel):
    email: Optional[str] = None

class VerificationConfirm(BaseModel):
    code: Optional[str] = None
    token: Optional[str] = None

class NotificationLogOut(BaseModel):
    id: int
    recipient_email: str
    event_type: str
    subject: str
    body: str
    status: str
    error_message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class SmtpStatusOut(BaseModel):
    configured: bool
    host: str
    port: Optional[int] = None
    from_email: str
    from_name: str
    use_tls: bool
    use_ssl: bool
    mode: str
    total_sent: int = 0
    total_simulated: int = 0
    total_failed: int = 0
