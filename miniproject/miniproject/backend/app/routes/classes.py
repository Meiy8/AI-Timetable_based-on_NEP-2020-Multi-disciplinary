from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database.session import get_db
from app.models.academic import ClassSection, Program, Department, StudentGroup
from app.schemas.academic import ClassSectionCreate, ClassSectionUpdate, ClassSectionOut, ProgramCreate, ProgramOut, StudentGroupCreate, StudentGroupOut
from app.services.auth_service import require_admin

router = APIRouter(tags=["Classes & Programs"])

@router.get("/classes", response_model=List[ClassSectionOut])
def get_classes(db: Session = Depends(get_db)):
    classes = db.query(ClassSection).all()
    results = []
    for c in classes:
        out = ClassSectionOut(
            id=c.id,
            department_id=c.department_id,
            program_id=c.program_id,
            name=c.name,
            year=c.year,
            semester=c.semester,
            section=c.section,
            student_strength=c.student_strength,
            department_code=c.department.code if c.department else None,
            department_name=c.department.name if c.department else None,
            student_groups=[
                StudentGroupOut(
                    id=g.id,
                    class_id=g.class_id,
                    name=g.name,
                    group_type=g.group_type,
                    student_count=g.student_count,
                    created_at=g.created_at
                ) for g in c.student_groups
            ],
            created_at=c.created_at
        )
        results.append(out)
    return results

@router.post("/classes", response_model=ClassSectionOut)
def create_class(cls_in: ClassSectionCreate, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    cls = ClassSection(
        department_id=cls_in.department_id,
        program_id=cls_in.program_id,
        name=cls_in.name,
        year=cls_in.year,
        semester=cls_in.semester,
        section=cls_in.section,
        student_strength=cls_in.student_strength
    )
    db.add(cls)
    db.commit()
    db.refresh(cls)
    # Default 2 lab batches
    db.add(StudentGroup(class_id=cls.id, name=f"{cls.name} - Batch 1", group_type="batch", student_count=cls.student_strength // 2))
    db.add(StudentGroup(class_id=cls.id, name=f"{cls.name} - Batch 2", group_type="batch", student_count=cls.student_strength // 2))
    db.commit()
    return cls

@router.put("/classes/{class_id}", response_model=ClassSectionOut)
def update_class(
    class_id: int,
    cls_in: ClassSectionUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    cls = db.query(ClassSection).filter(ClassSection.id == class_id).first()
    if not cls:
        raise HTTPException(status_code=404, detail="Class section not found")

    if cls_in.name is not None:
        cls.name = cls_in.name
    if cls_in.year is not None:
        cls.year = cls_in.year
    if cls_in.semester is not None:
        cls.semester = cls_in.semester
    if cls_in.section is not None:
        cls.section = cls_in.section
    if cls_in.student_strength is not None:
        cls.student_strength = cls_in.student_strength

    db.commit()
    db.refresh(cls)
    return cls

@router.delete("/classes/{class_id}")
def delete_class(
    class_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    cls = db.query(ClassSection).filter(ClassSection.id == class_id).first()
    if not cls:
        raise HTTPException(status_code=404, detail="Class section not found")

    db.delete(cls)
    db.commit()
    return {"message": "Class section deleted successfully"}


@router.get("/programs", response_model=List[ProgramOut])
def get_programs(db: Session = Depends(get_db)):
    progs = db.query(Program).all()
    return [
        ProgramOut(
            id=p.id,
            department_id=p.department_id,
            code=p.code,
            name=p.name,
            degree_level=p.degree_level,
            duration_years=p.duration_years,
            department_name=p.department.name if p.department else None,
            created_at=p.created_at
        ) for p in progs
    ]
