from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database.session import get_db
from app.models.faculty import Faculty, FacultySubject, FacultyAvailability
from app.models.academic import Department
from app.models.user import User
from app.schemas.faculty import FacultyCreate, FacultyUpdate, FacultyOut, FacultyAvailabilityOut
from app.services.auth_service import require_admin, get_current_user

router = APIRouter(prefix="/faculty", tags=["Faculty"])

@router.get("", response_model=List[FacultyOut])
def get_faculty_list(db: Session = Depends(get_db)):
    fac_list = db.query(Faculty).all()
    results = []
    for f in fac_list:
        assigned_s_ids = [fs.subject_id for fs in f.assigned_subjects]
        assigned_s_names = [fs.subject.name for fs in f.assigned_subjects if fs.subject]
        out = FacultyOut(
            id=f.id,
            faculty_id=f.faculty_id,
            name=f.name,
            email=f.email,
            department_id=f.department_id,
            designation=f.designation,
            max_periods_per_day=f.max_periods_per_day,
            max_periods_per_week=f.max_periods_per_week,
            preferred_periods=f.preferred_periods,
            is_active=f.is_active,
            department_name=f.department.name if f.department else None,
            department_code=f.department.code if f.department else None,
            assigned_subject_ids=assigned_s_ids,
            assigned_subject_names=assigned_s_names,
            availabilities=[
                FacultyAvailabilityOut(
                    id=fa.id,
                    faculty_id=fa.faculty_id,
                    day=fa.day,
                    period=fa.period,
                    is_available=fa.is_available,
                    is_preferred=fa.is_preferred,
                    reason=fa.reason
                ) for fa in f.availabilities
            ],
            created_at=f.created_at
        )
        results.append(out)
    return results

@router.post("", response_model=FacultyOut)
def create_faculty(fac_in: FacultyCreate, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    if db.query(Faculty).filter(Faculty.faculty_id == fac_in.faculty_id).first():
        raise HTTPException(status_code=400, detail="Faculty ID already exists")
    fac = Faculty(
        faculty_id=fac_in.faculty_id,
        name=fac_in.name,
        email=fac_in.email,
        department_id=fac_in.department_id,
        designation=fac_in.designation,
        max_periods_per_day=fac_in.max_periods_per_day,
        max_periods_per_week=fac_in.max_periods_per_week,
        preferred_periods=fac_in.preferred_periods,
        is_active=fac_in.is_active
    )
    db.add(fac)
    db.commit()
    db.refresh(fac)

    # Initialize default availability
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    for day in days:
        for p in range(1, 9):
            db.add(FacultyAvailability(faculty_id=fac.id, day=day, period=p, is_available=True))
    db.commit()
    db.refresh(fac)

    # Assign subjects if provided
    assigned_ids = []
    assigned_names = []
    if fac_in.assigned_subject_ids:
        for sid in fac_in.assigned_subject_ids:
            if sid:
                fs = FacultySubject(faculty_id=fac.id, subject_id=sid, is_primary=True)
                db.add(fs)
                assigned_ids.append(sid)
        db.commit()
        db.refresh(fac)
        assigned_names = [fs.subject.name for fs in fac.assigned_subjects if fs.subject]

    return FacultyOut(
        id=fac.id,
        faculty_id=fac.faculty_id,
        name=fac.name,
        email=fac.email,
        department_id=fac.department_id,
        designation=fac.designation,
        max_periods_per_day=fac.max_periods_per_day,
        max_periods_per_week=fac.max_periods_per_week,
        preferred_periods=fac.preferred_periods,
        is_active=fac.is_active,
        department_name=fac.department.name if fac.department else None,
        department_code=fac.department.code if fac.department else None,
        assigned_subject_ids=assigned_ids,
        assigned_subject_names=assigned_names,
        availabilities=[],
        created_at=fac.created_at
    )

@router.get("/profile/me", response_model=FacultyOut)
def get_faculty_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    fac = None
    if current_user.faculty_id:
        fac = db.query(Faculty).filter(Faculty.id == current_user.faculty_id).first()
    if not fac:
        fac = db.query(Faculty).filter(Faculty.email == current_user.email).first()
    if not fac:
        fac = db.query(Faculty).first()
    if not fac:
        raise HTTPException(status_code=404, detail="Faculty profile not found")

    assigned_s_ids = [fs.subject_id for fs in fac.assigned_subjects]
    assigned_s_names = [fs.subject.name for fs in fac.assigned_subjects if fs.subject]
    return FacultyOut(
        id=fac.id,
        faculty_id=fac.faculty_id,
        name=fac.name,
        email=fac.email,
        department_id=fac.department_id,
        designation=fac.designation,
        max_periods_per_day=fac.max_periods_per_day,
        max_periods_per_week=fac.max_periods_per_week,
        preferred_periods=fac.preferred_periods,
        is_active=fac.is_active,
        department_name=fac.department.name if fac.department else None,
        department_code=fac.department.code if fac.department else None,
        assigned_subject_ids=assigned_s_ids,
        assigned_subject_names=assigned_s_names,
        availabilities=[
            FacultyAvailabilityOut(
                id=fa.id,
                faculty_id=fa.faculty_id,
                day=fa.day,
                period=fa.period,
                is_available=fa.is_available,
                is_preferred=fa.is_preferred,
                reason=fa.reason
            ) for fa in fac.availabilities
        ],
        created_at=fac.created_at
    )

@router.put("/{fac_id}", response_model=FacultyOut)
def update_faculty(
    fac_id: int,
    fac_in: FacultyUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    fac = db.query(Faculty).filter(Faculty.id == fac_id).first()
    if not fac:
        raise HTTPException(status_code=404, detail="Faculty not found")

    if fac_in.name is not None:
        fac.name = fac_in.name
    if fac_in.email is not None and fac_in.email != fac.email:
        if db.query(Faculty).filter(Faculty.email == fac_in.email).first():
            raise HTTPException(status_code=400, detail="Faculty email already taken")
        fac.email = fac_in.email
    if fac_in.department_id is not None:
        fac.department_id = fac_in.department_id
    if fac_in.designation is not None:
        fac.designation = fac_in.designation
    if fac_in.max_periods_per_day is not None:
        fac.max_periods_per_day = fac_in.max_periods_per_day
    if fac_in.max_periods_per_week is not None:
        fac.max_periods_per_week = fac_in.max_periods_per_week
    if fac_in.preferred_periods is not None:
        fac.preferred_periods = fac_in.preferred_periods
    if fac_in.is_active is not None:
        fac.is_active = fac_in.is_active

    db.commit()
    db.refresh(fac)

    assigned_s_ids = [fs.subject_id for fs in fac.assigned_subjects]
    assigned_s_names = [fs.subject.name for fs in fac.assigned_subjects if fs.subject]
    return FacultyOut(
        id=fac.id,
        faculty_id=fac.faculty_id,
        name=fac.name,
        email=fac.email,
        department_id=fac.department_id,
        designation=fac.designation,
        max_periods_per_day=fac.max_periods_per_day,
        max_periods_per_week=fac.max_periods_per_week,
        preferred_periods=fac.preferred_periods,
        is_active=fac.is_active,
        department_name=fac.department.name if fac.department else None,
        department_code=fac.department.code if fac.department else None,
        assigned_subject_ids=assigned_s_ids,
        assigned_subject_names=assigned_s_names,
        availabilities=[],
        created_at=fac.created_at
    )

@router.delete("/{fac_id}")
def delete_faculty(
    fac_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    fac = db.query(Faculty).filter(Faculty.id == fac_id).first()
    if not fac:
        raise HTTPException(status_code=404, detail="Faculty not found")

    db.delete(fac)
    db.commit()
    return {"message": "Faculty member deleted successfully"}

