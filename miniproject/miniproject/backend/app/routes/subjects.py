from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database.session import get_db
from app.models.subject import Subject, CourseOffering, CourseEnrollment
from app.schemas.subject import SubjectCreate, SubjectUpdate, SubjectOut, CourseOfferingCreate, CourseOfferingOut
from app.services.auth_service import require_admin

router = APIRouter(prefix="/subjects", tags=["Subjects"])

@router.get("", response_model=List[SubjectOut])
def get_subjects(db: Session = Depends(get_db)):
    subjects = db.query(Subject).all()
    results = []
    for s in subjects:
        fac_names = [fs.faculty.name for fs in s.assigned_faculty if fs.faculty]
        out = SubjectOut(
            id=s.id,
            code=s.code,
            name=s.name,
            department_id=s.department_id,
            subject_type=s.subject_type,
            credits=s.credits,
            hours_per_week=s.hours_per_week,
            is_lab=s.is_lab,
            consecutive_periods=s.consecutive_periods,
            required_room_type=s.required_room_type,
            requires_batch_split=s.requires_batch_split,
            is_open_elective=s.is_open_elective,
            is_interdisciplinary=s.is_interdisciplinary,
            is_multidisciplinary=s.is_multidisciplinary,
            department_name=s.department.name if s.department else None,
            department_code=s.department.code if s.department else None,
            assigned_faculty_names=fac_names,
            created_at=s.created_at
        )
        results.append(out)
    return results

@router.post("", response_model=SubjectOut)
def create_subject(subj_in: SubjectCreate, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    if db.query(Subject).filter(Subject.code == subj_in.code).first():
        raise HTTPException(status_code=400, detail="Subject code already exists")
    s = Subject(
        code=subj_in.code.upper(),
        name=subj_in.name,
        department_id=subj_in.department_id,
        subject_type=subj_in.subject_type,
        credits=subj_in.credits,
        hours_per_week=subj_in.hours_per_week,
        is_lab=subj_in.is_lab,
        consecutive_periods=subj_in.consecutive_periods,
        required_room_type=subj_in.required_room_type,
        requires_batch_split=subj_in.requires_batch_split,
        is_open_elective=subj_in.is_open_elective,
        is_interdisciplinary=subj_in.is_interdisciplinary,
        is_multidisciplinary=subj_in.is_multidisciplinary
    )
    db.add(s)
    db.commit()
    db.refresh(s)

    assigned_names = []
    if subj_in.assigned_faculty_ids:
        from app.models.faculty import FacultySubject
        for fid in subj_in.assigned_faculty_ids:
            if fid:
                db.add(FacultySubject(faculty_id=fid, subject_id=s.id, is_primary=True))
        db.commit()
        db.refresh(s)
        assigned_names = [fs.faculty.name for fs in s.assigned_faculty if fs.faculty]

    return SubjectOut(
        id=s.id,
        code=s.code,
        name=s.name,
        department_id=s.department_id,
        subject_type=s.subject_type,
        credits=s.credits,
        hours_per_week=s.hours_per_week,
        is_lab=s.is_lab,
        consecutive_periods=s.consecutive_periods,
        required_room_type=s.required_room_type,
        requires_batch_split=s.requires_batch_split,
        is_open_elective=s.is_open_elective,
        is_interdisciplinary=s.is_interdisciplinary,
        is_multidisciplinary=s.is_multidisciplinary,
        department_name=s.department.name if s.department else None,
        department_code=s.department.code if s.department else None,
        assigned_faculty_names=assigned_names,
        created_at=s.created_at
    )

@router.put("/{subject_id}", response_model=SubjectOut)
def update_subject(
    subject_id: int,
    subj_in: SubjectUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    s = db.query(Subject).filter(Subject.id == subject_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Subject not found")

    if subj_in.name is not None:
        s.name = subj_in.name
    if subj_in.department_id is not None:
        s.department_id = subj_in.department_id
    if subj_in.subject_type is not None:
        s.subject_type = subj_in.subject_type
    if subj_in.credits is not None:
        s.credits = subj_in.credits
    if subj_in.hours_per_week is not None:
        s.hours_per_week = subj_in.hours_per_week
    if subj_in.is_lab is not None:
        s.is_lab = subj_in.is_lab
    if subj_in.consecutive_periods is not None:
        s.consecutive_periods = subj_in.consecutive_periods
    if subj_in.required_room_type is not None:
        s.required_room_type = subj_in.required_room_type
    if subj_in.requires_batch_split is not None:
        s.requires_batch_split = subj_in.requires_batch_split
    if subj_in.is_open_elective is not None:
        s.is_open_elective = subj_in.is_open_elective
    if subj_in.is_interdisciplinary is not None:
        s.is_interdisciplinary = subj_in.is_interdisciplinary
    if subj_in.is_multidisciplinary is not None:
        s.is_multidisciplinary = subj_in.is_multidisciplinary

    db.commit()
    db.refresh(s)
    return s

@router.delete("/{subject_id}")
def delete_subject(
    subject_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    s = db.query(Subject).filter(Subject.id == subject_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Subject not found")

    db.delete(s)
    db.commit()
    return {"message": "Subject deleted successfully"}

