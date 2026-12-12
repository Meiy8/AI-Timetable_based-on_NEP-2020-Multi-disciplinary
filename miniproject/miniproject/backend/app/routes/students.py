from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database.session import get_db
from app.models.student import Student
from app.models.academic import Department, ClassSection
from app.models.user import User
from app.schemas.student import StudentCreate, StudentUpdate, StudentOut
from app.services.auth_service import require_admin, get_current_user
from app.services.auth_service import get_password_hash

router = APIRouter(prefix="/students", tags=["Students"])

@router.get("", response_model=List[StudentOut])
def get_students(
    department_id: Optional[int] = None,
    class_id: Optional[int] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    q = db.query(Student)
    if department_id:
        q = q.filter(Student.department_id == department_id)
    if class_id:
        q = q.filter(Student.class_id == class_id)
    if search:
        search_filter = f"%{search}%"
        q = q.filter(
            (Student.name.ilike(search_filter)) |
            (Student.register_number.ilike(search_filter)) |
            (Student.email.ilike(search_filter))
        )
    
    students = q.order_by(Student.register_number.asc()).all()
    results = []
    for s in students:
        out = StudentOut(
            id=s.id,
            register_number=s.register_number,
            name=s.name,
            email=s.email,
            department_id=s.department_id,
            class_id=s.class_id,
            year=s.year,
            semester=s.semester,
            section=s.section,
            is_active=s.is_active,
            department_name=s.department.name if s.department else None,
            department_code=s.department.code if s.department else None,
            class_name=s.class_section.name if s.class_section else None,
            created_at=s.created_at
        )
        results.append(out)
    return results

@router.get("/profile/me", response_model=StudentOut)
def get_student_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    student = None
    if current_user.student_id:
        student = db.query(Student).filter(Student.id == current_user.student_id).first()
    
    if not student and current_user.class_id:
        # Fallback to student by email or class section match
        student = db.query(Student).filter(Student.email == current_user.email).first()
        if not student:
            student = db.query(Student).filter(Student.class_id == current_user.class_id).first()

    if not student:
        # If no student record exists yet, synthesize from user info
        cls = db.query(ClassSection).filter(ClassSection.id == current_user.class_id).first() if current_user.class_id else None
        dept = db.query(Department).filter(Department.id == current_user.department_id).first() if current_user.department_id else None
        return StudentOut(
            id=0,
            register_number="REG-2024-CSE-001",
            name=current_user.full_name,
            email=current_user.email,
            department_id=current_user.department_id or 1,
            class_id=current_user.class_id or 1,
            year=cls.year if cls else 3,
            semester=cls.semester if cls else 5,
            section=cls.section if cls else "A",
            is_active=True,
            department_name=dept.name if dept else "Computer Science & Engineering",
            department_code=dept.code if dept else "CSE",
            class_name=cls.name if cls else "CSE-A"
        )

    return StudentOut(
        id=student.id,
        register_number=student.register_number,
        name=student.name,
        email=student.email,
        department_id=student.department_id,
        class_id=student.class_id,
        year=student.year,
        semester=student.semester,
        section=student.section,
        is_active=student.is_active,
        department_name=student.department.name if student.department else None,
        department_code=student.department.code if student.department else None,
        class_name=student.class_section.name if student.class_section else None,
        created_at=student.created_at
    )

@router.get("/{student_id}", response_model=StudentOut)
def get_student(student_id: int, db: Session = Depends(get_db)):
    s = db.query(Student).filter(Student.id == student_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Student not found")
    return StudentOut(
        id=s.id,
        register_number=s.register_number,
        name=s.name,
        email=s.email,
        department_id=s.department_id,
        class_id=s.class_id,
        year=s.year,
        semester=s.semester,
        section=s.section,
        is_active=s.is_active,
        department_name=s.department.name if s.department else None,
        department_code=s.department.code if s.department else None,
        class_name=s.class_section.name if s.class_section else None,
        created_at=s.created_at
    )

@router.post("", response_model=StudentOut)
def create_student(
    stud_in: StudentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    if db.query(Student).filter(Student.register_number == stud_in.register_number).first():
        raise HTTPException(status_code=400, detail="Register number already exists")
    if db.query(Student).filter(Student.email == stud_in.email).first():
        raise HTTPException(status_code=400, detail="Student email already exists")

    cls = db.query(ClassSection).filter(ClassSection.id == stud_in.class_id).first()
    if not cls:
        raise HTTPException(status_code=404, detail="Class section not found")

    student = Student(
        register_number=stud_in.register_number.upper(),
        name=stud_in.name,
        email=stud_in.email,
        department_id=stud_in.department_id,
        class_id=stud_in.class_id,
        year=stud_in.year or cls.year,
        semester=stud_in.semester or cls.semester,
        section=stud_in.section or cls.section,
        is_active=stud_in.is_active
    )
    db.add(student)
    db.commit()
    db.refresh(student)

    # Automatically create user login account for the student if not already present
    existing_user = db.query(User).filter((User.username == student.register_number) | (User.email == student.email)).first()
    if not existing_user:
        new_user = User(
            username=student.register_number.lower(),
            email=student.email,
            hashed_password=get_password_hash("student123"),
            full_name=student.name,
            role="student",
            department_id=student.department_id,
            class_id=student.class_id,
            student_id=student.id,
            is_active=True
        )
        db.add(new_user)
        db.commit()

    return StudentOut(
        id=student.id,
        register_number=student.register_number,
        name=student.name,
        email=student.email,
        department_id=student.department_id,
        class_id=student.class_id,
        year=student.year,
        semester=student.semester,
        section=student.section,
        is_active=student.is_active,
        department_name=student.department.name if student.department else None,
        department_code=student.department.code if student.department else None,
        class_name=student.class_section.name if student.class_section else None,
        created_at=student.created_at
    )

@router.put("/{student_id}", response_model=StudentOut)
def update_student(
    student_id: int,
    stud_in: StudentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    if stud_in.register_number and stud_in.register_number != student.register_number:
        if db.query(Student).filter(Student.register_number == stud_in.register_number).first():
            raise HTTPException(status_code=400, detail="Register number already taken")
        student.register_number = stud_in.register_number.upper()

    if stud_in.email and stud_in.email != student.email:
        if db.query(Student).filter(Student.email == stud_in.email).first():
            raise HTTPException(status_code=400, detail="Email already taken")
        student.email = stud_in.email

    if stud_in.name is not None:
        student.name = stud_in.name
    if stud_in.department_id is not None:
        student.department_id = stud_in.department_id
    if stud_in.class_id is not None:
        student.class_id = stud_in.class_id
    if stud_in.year is not None:
        student.year = stud_in.year
    if stud_in.semester is not None:
        student.semester = stud_in.semester
    if stud_in.section is not None:
        student.section = stud_in.section
    if stud_in.is_active is not None:
        student.is_active = stud_in.is_active

    db.commit()
    db.refresh(student)

    return StudentOut(
        id=student.id,
        register_number=student.register_number,
        name=student.name,
        email=student.email,
        department_id=student.department_id,
        class_id=student.class_id,
        year=student.year,
        semester=student.semester,
        section=student.section,
        is_active=student.is_active,
        department_name=student.department.name if student.department else None,
        department_code=student.department.code if student.department else None,
        class_name=student.class_section.name if student.class_section else None,
        created_at=student.created_at
    )

@router.delete("/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    db.query(User).filter(User.student_id == student_id).delete()
    db.delete(student)
    db.commit()
    return {"message": "Student deleted successfully"}
