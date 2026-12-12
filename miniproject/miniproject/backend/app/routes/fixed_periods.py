from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database.session import get_db
from app.models.fixed_period import FixedPeriod
from app.models.academic import ClassSection, Department
from app.models.subject import Subject
from app.models.faculty import Faculty
from app.models.room import Room
from app.schemas.fixed_period import FixedPeriodCreate, FixedPeriodUpdate, FixedPeriodOut
from app.services.auth_service import require_admin

router = APIRouter(prefix="/fixed-periods", tags=["Fixed / Locked Periods 🔒"])

@router.get("", response_model=List[FixedPeriodOut])
def get_fixed_periods(db: Session = Depends(get_db)):
    fps = db.query(FixedPeriod).all()
    results = []
    for fp in fps:
        out = FixedPeriodOut(
            id=fp.id,
            department_id=fp.department_id,
            class_id=fp.class_id,
            day=fp.day,
            period=fp.period,
            activity_type=fp.activity_type,
            subject_id=fp.subject_id,
            faculty_id=fp.faculty_id,
            room_id=fp.room_id,
            student_group_id=fp.student_group_id,
            description=fp.description,
            is_locked=fp.is_locked,
            department_name=fp.department.name if fp.department else None,
            department_code=fp.department.code if fp.department else None,
            class_name=fp.class_section.name if fp.class_section else "All Classes",
            subject_code=fp.subject.code if fp.subject else None,
            subject_name=fp.subject.name if fp.subject else None,
            faculty_name=fp.faculty.name if fp.faculty else None,
            room_number=fp.room.room_number if fp.room else None,
            group_name=fp.student_group.name if fp.student_group else None,
            created_at=fp.created_at,
            updated_at=fp.updated_at
        )
        results.append(out)
    return results

@router.post("", response_model=FixedPeriodOut)
def create_fixed_period(
    fp_in: FixedPeriodCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    # Check if a fixed period already exists at this slot for this class
    existing = db.query(FixedPeriod).filter(
        FixedPeriod.day == fp_in.day,
        FixedPeriod.period == fp_in.period,
        FixedPeriod.class_id == fp_in.class_id
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"A fixed period '{existing.activity_type}' already exists on {fp_in.day} Period {fp_in.period} for this class."
        )

    fp = FixedPeriod(
        department_id=fp_in.department_id,
        class_id=fp_in.class_id,
        day=fp_in.day,
        period=fp_in.period,
        activity_type=fp_in.activity_type,
        subject_id=fp_in.subject_id,
        faculty_id=fp_in.faculty_id,
        room_id=fp_in.room_id,
        student_group_id=fp_in.student_group_id,
        description=fp_in.description,
        is_locked=fp_in.is_locked
    )
    db.add(fp)
    db.commit()
    db.refresh(fp)
    return fp

@router.put("/{fp_id}", response_model=FixedPeriodOut)
def update_fixed_period(
    fp_id: int,
    fp_in: FixedPeriodUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    fp = db.query(FixedPeriod).filter(FixedPeriod.id == fp_id).first()
    if not fp:
        raise HTTPException(status_code=404, detail="Fixed period not found")

    # If currently locked and user attempts to edit fields without explicitly passing is_locked=False
    if fp.is_locked and fp_in.is_locked is not False and (
        (fp_in.day is not None and fp_in.day != fp.day) or
        (fp_in.period is not None and fp_in.period != fp.period) or
        (fp_in.subject_id is not None and fp_in.subject_id != fp.subject_id)
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This period is locked and protected from AI modification. Unlock it first to make changes."
        )

    update_data = fp_in.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        setattr(fp, field, val)

    db.commit()
    db.refresh(fp)
    return fp

@router.delete("/{fp_id}")
def delete_fixed_period(
    fp_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    fp = db.query(FixedPeriod).filter(FixedPeriod.id == fp_id).first()
    if not fp:
        raise HTTPException(status_code=404, detail="Fixed period not found")
    db.delete(fp)
    db.commit()
    return {"message": "Fixed period removed successfully"}
