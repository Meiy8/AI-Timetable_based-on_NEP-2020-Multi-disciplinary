from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class StudentBase(BaseModel):
    register_number: str
    name: str
    email: EmailStr
    department_id: int
    class_id: int
    year: int = 3
    semester: int = 5
    section: str = "A"
    is_active: bool = True

class StudentCreate(StudentBase):
    pass

class StudentUpdate(BaseModel):
    register_number: Optional[str] = None
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    department_id: Optional[int] = None
    class_id: Optional[int] = None
    year: Optional[int] = None
    semester: Optional[int] = None
    section: Optional[str] = None
    is_active: Optional[bool] = None

class StudentOut(StudentBase):
    id: int
    department_name: Optional[str] = None
    department_code: Optional[str] = None
    class_name: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
