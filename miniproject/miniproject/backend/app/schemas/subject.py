from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class CourseEnrollmentBase(BaseModel):
    class_id: int
    student_group_id: Optional[int] = None
    enrolled_count: int = 30

class CourseEnrollmentCreate(CourseEnrollmentBase):
    offering_id: int

class CourseEnrollmentOut(CourseEnrollmentBase):
    id: int
    class_name: Optional[str] = None
    group_name: Optional[str] = None
    class Config:
        from_attributes = True

class CourseOfferingBase(BaseModel):
    subject_id: int
    class_id: Optional[int] = None
    faculty_id: Optional[int] = None
    room_id: Optional[int] = None
    semester: int = 5
    academic_year: str = "2026-2027"
    is_shared: bool = False

class CourseOfferingCreate(CourseOfferingBase):
    enrolled_classes: Optional[List[CourseEnrollmentBase]] = []

class CourseOfferingOut(CourseOfferingBase):
    id: int
    subject_code: Optional[str] = None
    subject_name: Optional[str] = None
    class_name: Optional[str] = None
    faculty_name: Optional[str] = None
    room_number: Optional[str] = None
    enrollments: List[CourseEnrollmentOut] = []
    class Config:
        from_attributes = True

class SubjectBase(BaseModel):
    code: str
    name: str
    department_id: int
    subject_type: str = "Core"
    credits: int = 3
    hours_per_week: int = 3
    is_lab: bool = False
    consecutive_periods: int = 1
    required_room_type: str = "Classroom"
    requires_batch_split: bool = False
    is_open_elective: bool = False
    is_interdisciplinary: bool = False
    is_multidisciplinary: bool = False

class SubjectCreate(SubjectBase):
    assigned_faculty_ids: Optional[List[int]] = []

class SubjectUpdate(BaseModel):
    name: Optional[str] = None
    department_id: Optional[int] = None
    subject_type: Optional[str] = None
    credits: Optional[int] = None
    hours_per_week: Optional[int] = None
    is_lab: Optional[bool] = None
    consecutive_periods: Optional[int] = None
    required_room_type: Optional[str] = None
    requires_batch_split: Optional[bool] = None
    is_open_elective: Optional[bool] = None
    is_interdisciplinary: Optional[bool] = None
    is_multidisciplinary: Optional[bool] = None
    assigned_faculty_ids: Optional[List[int]] = None

class SubjectOut(SubjectBase):
    id: int
    department_name: Optional[str] = None
    department_code: Optional[str] = None
    assigned_faculty_names: List[str] = []
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True
