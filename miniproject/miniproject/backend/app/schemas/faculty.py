from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class FacultyAvailabilityBase(BaseModel):
    day: str
    period: int
    is_available: bool = True
    is_preferred: bool = False
    reason: Optional[str] = None

class FacultyAvailabilityCreate(FacultyAvailabilityBase):
    faculty_id: int

class FacultyAvailabilityOut(FacultyAvailabilityBase):
    id: int
    faculty_id: int
    class Config:
        from_attributes = True

class FacultyBase(BaseModel):
    faculty_id: str
    name: str
    email: EmailStr
    department_id: int
    designation: str = "Assistant Professor"
    max_periods_per_day: int = 4
    max_periods_per_week: int = 18
    preferred_periods: Optional[str] = None
    is_active: bool = True

class FacultyCreate(FacultyBase):
    assigned_subject_ids: Optional[List[int]] = []

class FacultyOut(FacultyBase):
    id: int
    department_name: Optional[str] = None
    department_code: Optional[str] = None
    assigned_subject_ids: List[int] = []
    assigned_subject_names: List[str] = []
    availabilities: List[FacultyAvailabilityOut] = []
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True

class FacultyUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    department_id: Optional[int] = None
    designation: Optional[str] = None
    max_periods_per_day: Optional[int] = None
    max_periods_per_week: Optional[int] = None
    preferred_periods: Optional[str] = None
    is_active: Optional[bool] = None

class BatchAvailabilityUpdate(BaseModel):
    faculty_id: int
    availabilities: List[FacultyAvailabilityBase]

class FacultyLeaveCreate(BaseModel):
    leave_date: str  # e.g. "2026-09-28" or "28/09/2026"
    day: Optional[str] = None  # Optional, will be auto-calculated from date if omitted
    is_full_day: bool = False
    start_time: Optional[str] = None  # e.g. "10:00 AM"
    end_time: Optional[str] = None  # e.g. "01:00 PM"
    period_start: Optional[int] = 1
    period_end: Optional[int] = 8
    reason: Optional[str] = None

class FacultyLeaveOut(BaseModel):
    id: int
    faculty_id: int
    faculty_name: Optional[str] = None
    department_name: Optional[str] = None
    leave_date: str
    day: str
    is_full_day: bool
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    period_start: int
    period_end: int
    periods_affected: Optional[str] = None
    reason: Optional[str] = None
    status: str
    suggested_replacement_faculty_id: Optional[int] = None
    suggested_replacement_name: Optional[str] = None
    ai_explanation: Optional[str] = None
    affected_entries_json: Optional[str] = None
    created_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[str] = None

    class Config:
        from_attributes = True

class ManualAssignRequest(BaseModel):
    replacement_faculty_id: int
