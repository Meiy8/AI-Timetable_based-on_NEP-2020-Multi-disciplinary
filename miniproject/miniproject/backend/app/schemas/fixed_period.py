from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class FixedPeriodBase(BaseModel):
    department_id: Optional[int] = None
    class_id: Optional[int] = None
    day: str  # Monday, Tuesday, Wednesday, Thursday, Friday, Saturday
    period: int  # 1 to 8
    activity_type: str  # Laboratory, Counselling, Library, Sports, Seminar, Placement Training, Club Activity, Lunch Break, Institutional Activity, Custom
    subject_id: Optional[int] = None
    faculty_id: Optional[int] = None
    room_id: Optional[int] = None
    student_group_id: Optional[int] = None
    description: Optional[str] = None
    is_locked: bool = True

class FixedPeriodCreate(FixedPeriodBase):
    pass

class FixedPeriodUpdate(BaseModel):
    department_id: Optional[int] = None
    class_id: Optional[int] = None
    day: Optional[str] = None
    period: Optional[int] = None
    activity_type: Optional[str] = None
    subject_id: Optional[int] = None
    faculty_id: Optional[int] = None
    room_id: Optional[int] = None
    student_group_id: Optional[int] = None
    description: Optional[str] = None
    is_locked: Optional[bool] = None

class FixedPeriodOut(FixedPeriodBase):
    id: int
    department_name: Optional[str] = None
    department_code: Optional[str] = None
    class_name: Optional[str] = None
    subject_code: Optional[str] = None
    subject_name: Optional[str] = None
    faculty_name: Optional[str] = None
    room_number: Optional[str] = None
    group_name: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
