from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class InstitutionBase(BaseModel):
    name: str
    academic_year: str = "2026-2027"
    semester_type: str = "Odd"
    working_days: int = 6
    periods_per_day: int = 8
    slot_duration_minutes: int = 50
    start_time: str = "09:00"
    end_time: str = "17:00"
    lunch_period: int = 4

class InstitutionOut(InstitutionBase):
    id: int
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True

class DepartmentBase(BaseModel):
    code: str
    name: str
    description: Optional[str] = None
    head_of_department: Optional[str] = None

class DepartmentCreate(DepartmentBase):
    pass

class DepartmentUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    head_of_department: Optional[str] = None

class DepartmentOut(DepartmentBase):
    id: int
    created_at: Optional[datetime] = None
    faculty_count: Optional[int] = 0
    classes_count: Optional[int] = 0
    subjects_count: Optional[int] = 0
    class Config:
        from_attributes = True

class ProgramBase(BaseModel):
    department_id: int
    code: str
    name: str
    degree_level: str = "Undergraduate"
    duration_years: int = 4

class ProgramCreate(ProgramBase):
    pass

class ProgramOut(ProgramBase):
    id: int
    created_at: Optional[datetime] = None
    department_name: Optional[str] = None
    class Config:
        from_attributes = True

class StudentGroupBase(BaseModel):
    class_id: int
    name: str
    group_type: str = "batch"
    student_count: int = 30

class StudentGroupCreate(StudentGroupBase):
    pass

class StudentGroupOut(StudentGroupBase):
    id: int
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True

class ClassSectionBase(BaseModel):
    department_id: int
    program_id: Optional[int] = None
    name: str
    year: int = 3
    semester: int = 5
    section: str = "A"
    student_strength: int = 60

class ClassSectionCreate(ClassSectionBase):
    pass

class ClassSectionUpdate(BaseModel):
    name: Optional[str] = None
    year: Optional[int] = None
    semester: Optional[int] = None
    section: Optional[str] = None
    student_strength: Optional[int] = None

class ClassSectionOut(ClassSectionBase):
    id: int
    department_code: Optional[str] = None
    department_name: Optional[str] = None
    student_groups: List[StudentGroupOut] = []
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True
