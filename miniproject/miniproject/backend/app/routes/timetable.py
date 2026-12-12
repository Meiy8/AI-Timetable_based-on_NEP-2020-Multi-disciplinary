from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database.session import get_db
from app.models.timetable import TimetableVersion, TimetableEntry, GenerationRun, ConflictLog
from app.models.academic import Department, ClassSection, Institution
from app.models.faculty import Faculty, FacultyAvailability
from app.models.room import Room, RoomAvailability
from app.models.subject import Subject, CourseOffering, CourseEnrollment
from app.models.fixed_period import FixedPeriod
from app.schemas.timetable import (
    TimetableEntryOut, TimetableEntryUpdate, TimetableEntrySwap, ConflictLogOut, TimetableVersionOut,
    GenerationRequest, PartialRegenerationRequest, GenerationResult
)
from app.ai.timetable_generator import TimetableGeneratorService
from app.ai.optimizer import TimetablePartialRegenerator
from app.ai.conflict_checker import ConflictChecker
from app.services.auth_service import require_admin, get_current_user

router = APIRouter(prefix="/timetable", tags=["Timetable Engine & Grid"])

@router.get("", response_model=List[TimetableEntryOut])
def get_current_timetable(
    version_id: Optional[int] = None,
    department_id: Optional[int] = None,
    class_id: Optional[int] = None,
    faculty_id: Optional[int] = None,
    room_id: Optional[int] = None,
    day: Optional[str] = None,
    published_only: Optional[bool] = False,
    db: Session = Depends(get_db)
):
    # If version_id not provided, fetch current active version
    if not version_id:
        if published_only:
            active_ver = db.query(TimetableVersion).filter(TimetableVersion.is_published == True).first()
            if not active_ver:
                # If no version explicitly marked published, fallback to active
                active_ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
        else:
            active_ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()

        if not active_ver:
            # Try latest version
            active_ver = db.query(TimetableVersion).order_by(TimetableVersion.version_number.desc()).first()
        if not active_ver:
            return []
        version_id = active_ver.id

    q = db.query(TimetableEntry).filter(TimetableEntry.version_id == version_id)

    if department_id:
        q = q.filter(TimetableEntry.department_id == department_id)
    if class_id:
        q = q.filter(TimetableEntry.class_id == class_id)
    if faculty_id:
        q = q.filter(TimetableEntry.faculty_id == faculty_id)
    if room_id:
        q = q.filter(TimetableEntry.room_id == room_id)
    if day:
        q = q.filter(TimetableEntry.day == day)

    entries = q.all()
    results = []
    for e in entries:
        out = TimetableEntryOut(
            id=e.id,
            version_id=e.version_id,
            department_id=e.department_id,
            class_id=e.class_id,
            subject_id=e.subject_id,
            faculty_id=e.faculty_id,
            room_id=e.room_id,
            student_group_id=e.student_group_id,
            day=e.day,
            period=e.period,
            is_locked=e.is_locked,
            is_ai_generated=e.is_ai_generated,
            activity_type=e.activity_type,
            notes=e.notes,
            department_name=e.department.name if e.department else None,
            department_code=e.department.code if e.department else None,
            class_name=e.class_section.name if e.class_section else None,
            subject_code=e.subject.code if e.subject else None,
            subject_name=e.subject.name if e.subject else None,
            subject_type=e.subject.subject_type if e.subject else None,
            is_lab=e.subject.is_lab if e.subject else False,
            is_open_elective=e.subject.is_open_elective if e.subject else False,
            faculty_name=e.faculty.name if e.faculty else None,
            room_number=e.room.room_number if e.room else None,
            room_type=e.room.room_type if e.room else None,
            group_name=e.student_group.name if e.student_group else None,
            created_at=e.created_at
        )
        results.append(out)
    return results

@router.post("/generate", response_model=GenerationResult)
def generate_optimal_timetable(
    req: GenerationRequest,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    result = TimetableGeneratorService.generate(
        db=db,
        title=req.title or "Master Timetable",
        department_ids=req.department_ids,
        semester=req.semester or 5,
        max_solver_time_seconds=req.max_solver_time_seconds or 30,
        soft_weights=req.soft_weights,
        user_name=current_user.full_name
    )

    # Automatically dispatch notifications to verified accounts whenever timetable is generated
    try:
        from app.services.email_service import EmailService
        slots_count = 0
        if "version_id" in result:
            slots_count = db.query(TimetableEntry).filter(TimetableEntry.version_id == result["version_id"]).count()
        EmailService.notify_verified_accounts_on_generation(
            db=db,
            version_number=result.get("version_number", 1),
            title=req.title or "Master Timetable",
            total_slots=slots_count,
            fitness_score=result.get("soft_score", 95.0),
            generated_by=current_user.full_name
        )
    except Exception as e_notify:
        print(f"[!] Notification dispatch on generation note: {e_notify}")

    return result

@router.post("/regenerate")
def regenerate_partial_timetable(
    req: PartialRegenerationRequest,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    active_ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
    if not active_ver:
        raise HTTPException(status_code=400, detail="No active timetable found to regenerate. Run full generation first.")

    current_entries_db = db.query(TimetableEntry).filter(TimetableEntry.version_id == active_ver.id).all()
    current_entries = [{
        "department_id": e.department_id,
        "class_id": e.class_id,
        "subject_id": e.subject_id,
        "faculty_id": e.faculty_id,
        "room_id": e.room_id,
        "student_group_id": e.student_group_id,
        "day": e.day,
        "period": e.period,
        "is_locked": e.is_locked,
        "is_ai_generated": e.is_ai_generated,
        "activity_type": e.activity_type,
        "notes": e.notes
    } for e in current_entries_db]

    # Load academic data
    inst = db.query(Institution).first()
    working_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"][:(inst.working_days if inst else 6)]
    periods_per_day = inst.periods_per_day if inst else 8

    departments = [{"id": d.id, "code": d.code, "name": d.name} for d in db.query(Department).all()]
    classes = [{"id": c.id, "name": c.name, "department_id": c.department_id, "student_strength": c.student_strength} for c in db.query(ClassSection).all()]
    faculty_list = [{"id": f.id, "name": f.name, "faculty_id": f.faculty_id, "max_periods_per_day": f.max_periods_per_day, "max_periods_per_week": f.max_periods_per_week} for f in db.query(Faculty).filter(Faculty.is_active == True).all()]
    subjects_list = [{
        "id": s.id, "code": s.code, "name": s.name, "department_id": s.department_id,
        "hours_per_week": s.hours_per_week, "is_lab": s.is_lab, "consecutive_periods": s.consecutive_periods,
        "required_room_type": s.required_room_type, "is_open_elective": s.is_open_elective,
        "is_interdisciplinary": s.is_interdisciplinary, "is_multidisciplinary": s.is_multidisciplinary
    } for s in db.query(Subject).all()]
    rooms_list = [{"id": r.id, "room_number": r.room_number, "room_type": r.room_type, "capacity": r.capacity, "is_active": r.is_active} for r in db.query(Room).filter(Room.is_active == True).all()]
    course_offerings = [{"id": o.id, "subject_id": o.subject_id, "class_id": o.class_id, "faculty_id": o.faculty_id, "room_id": o.room_id, "is_shared": o.is_shared} for o in db.query(CourseOffering).all()]
    course_enrollments = [{"id": e.id, "offering_id": e.offering_id, "class_id": e.class_id, "student_group_id": e.student_group_id, "enrolled_count": e.enrolled_count} for e in db.query(CourseEnrollment).all()]
    fac_avail = [{"faculty_id": fa.faculty_id, "day": fa.day, "period": fa.period, "is_available": fa.is_available, "is_preferred": fa.is_preferred} for fa in db.query(FacultyAvailability).all()]
    room_avail = [{"room_id": ra.room_id, "day": ra.day, "period": ra.period, "is_available": ra.is_available} for ra in db.query(RoomAvailability).all()]
    fixed_periods = [{
        "id": fp.id, "department_id": fp.department_id, "class_id": fp.class_id, "day": fp.day, "period": fp.period,
        "activity_type": fp.activity_type, "subject_id": fp.subject_id, "faculty_id": fp.faculty_id,
        "room_id": fp.room_id, "student_group_id": fp.student_group_id, "description": fp.description, "is_locked": fp.is_locked
    } for fp in db.query(FixedPeriod).filter(FixedPeriod.is_locked == True).all()]

    all_academic_data = {
        "working_days": working_days,
        "periods_per_day": periods_per_day,
        "departments": departments,
        "classes": classes,
        "faculty": faculty_list,
        "subjects": subjects_list,
        "rooms": rooms_list,
        "course_offerings": course_offerings,
        "course_enrollments": course_enrollments,
        "faculty_availabilities": fac_avail,
        "room_availabilities": room_avail,
        "fixed_periods": fixed_periods,
        "soft_weights": None
    }

    # If unavailable slot was given, update availability in DB
    if req.affected_faculty_id and req.unavailable_day and req.unavailable_period:
        fa = db.query(FacultyAvailability).filter(
            FacultyAvailability.faculty_id == req.affected_faculty_id,
            FacultyAvailability.day == req.unavailable_day,
            FacultyAvailability.period == req.unavailable_period
        ).first()
        if fa:
            fa.is_available = False
            fa.reason = req.reason
        else:
            db.add(FacultyAvailability(
                faculty_id=req.affected_faculty_id,
                day=req.unavailable_day,
                period=req.unavailable_period,
                is_available=False,
                reason=req.reason
            ))
        db.commit()

    success, new_entries, opt_stats = TimetablePartialRegenerator.regenerate_minimal_churn(
        current_entries=current_entries,
        affected_faculty_id=req.affected_faculty_id,
        affected_room_id=req.affected_room_id,
        affected_class_id=req.affected_class_id,
        unavailable_day=req.unavailable_day,
        unavailable_period=req.unavailable_period,
        all_academic_data=all_academic_data
    )

    if not success:
        raise HTTPException(status_code=400, detail=opt_stats.get("message", "Partial regeneration failed to find feasible schedule."))

    # Save new version
    db.query(TimetableVersion).filter(TimetableVersion.is_active == True).update({"is_active": False})
    last_ver = db.query(TimetableVersion).order_by(TimetableVersion.version_number.desc()).first()
    next_ver_num = (last_ver.version_number + 1) if last_ver else 1

    new_version = TimetableVersion(
        version_number=next_ver_num,
        title=f"Regenerated Timetable (v{next_ver_num})",
        description=f"Partial regeneration after constraint update: {req.reason}",
        is_active=True,
        hard_conflicts_count=0,
        soft_fitness_score=active_ver.soft_fitness_score,
        total_slots_scheduled=len(new_entries),
        fixed_periods_count=opt_stats.get("locked_periods_preserved", 0),
        created_by=current_user.full_name
    )
    db.add(new_version)
    db.flush()

    for e in new_entries:
        db.add(TimetableEntry(
            version_id=new_version.id,
            department_id=e["department_id"],
            class_id=e["class_id"],
            subject_id=e["subject_id"],
            faculty_id=e.get("faculty_id"),
            room_id=e.get("room_id"),
            student_group_id=e.get("student_group_id"),
            day=e["day"],
            period=e["period"],
            is_locked=e.get("is_locked", False),
            is_ai_generated=e.get("is_ai_generated", True),
            activity_type=e.get("activity_type", "Lecture"),
            notes=e.get("notes")
        ))
    db.commit()

    # Automatically dispatch notifications to verified accounts whenever timetable is regenerated
    try:
        from app.services.email_service import EmailService
        EmailService.notify_verified_accounts_on_generation(
            db=db,
            version_number=new_version.version_number,
            title=new_version.title,
            total_slots=len(new_entries),
            fitness_score=new_version.soft_fitness_score,
            generated_by=current_user.full_name
        )
    except Exception as e_notify:
        print(f"[!] Notification dispatch on regeneration note: {e_notify}")

    return {
        "success": True,
        "version_id": new_version.id,
        "version_number": new_version.version_number,
        "message": opt_stats.get("message"),
        "stats": opt_stats
    }

@router.get("/versions", response_model=List[TimetableVersionOut])
def get_versions(db: Session = Depends(get_db)):
    return db.query(TimetableVersion).order_by(TimetableVersion.version_number.desc()).all()

@router.post("/versions/{version_id}/restore")
def restore_version(version_id: int, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    target_ver = db.query(TimetableVersion).filter(TimetableVersion.id == version_id).first()
    if not target_ver:
        raise HTTPException(status_code=404, detail="Version not found")

    db.query(TimetableVersion).update({"is_active": False})
    target_ver.is_active = True
    db.commit()
    return {"message": f"Successfully restored Version {target_ver.version_number} as active master timetable."}

@router.get("/conflicts", response_model=List[ConflictLogOut])
def get_conflicts(version_id: Optional[int] = None, db: Session = Depends(get_db)):
    q = db.query(ConflictLog)
    if version_id:
        q = q.filter(ConflictLog.version_id == version_id)
    else:
        active_ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
        if active_ver:
            q = q.filter(ConflictLog.version_id == active_ver.id)
    return q.all()

@router.get("/validate")
def validate_current_schedule(db: Session = Depends(get_db)):
    active_ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
    if not active_ver:
        return {"is_valid": False, "message": "No active timetable generated yet."}

    conflicts = db.query(ConflictLog).filter(ConflictLog.version_id == active_ver.id).all()
    return {
        "is_valid": len(conflicts) == 0,
        "version_number": active_ver.version_number,
        "hard_conflicts_count": len(conflicts),
        "soft_fitness_score": active_ver.soft_fitness_score,
        "fixed_periods_count": active_ver.fixed_periods_count,
        "conflicts": [c.description for c in conflicts]
    }

@router.post("/versions/{version_id}/approve")
def approve_version(version_id: int, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    ver = db.query(TimetableVersion).filter(TimetableVersion.id == version_id).first()
    if not ver:
        raise HTTPException(status_code=404, detail="Version not found")

    ver.is_approved = True
    ver.approved_at = datetime.utcnow()
    ver.approved_by = current_user.full_name
    db.commit()
    return {"message": f"Timetable Version {ver.version_number} has been officially approved by {current_user.full_name}."}

@router.post("/versions/{version_id}/publish")
def publish_version(version_id: int, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    ver = db.query(TimetableVersion).filter(TimetableVersion.id == version_id).first()
    if not ver:
        raise HTTPException(status_code=404, detail="Version not found")

    # Mark all other versions as unpublished
    db.query(TimetableVersion).update({"is_published": False, "is_active": False})
    ver.is_active = True
    ver.is_approved = True
    ver.is_published = True
    ver.published_at = datetime.utcnow()
    ver.published_by = current_user.full_name
    if not ver.approved_at:
        ver.approved_at = datetime.utcnow()
        ver.approved_by = current_user.full_name
    db.commit()

    # Detect changes compared to previous published version and notify affected users
    change_stats = {}
    try:
        from app.services.change_detection_service import TimetableChangeDetector
        change_stats = TimetableChangeDetector.detect_and_notify_changes(db=db, new_version_id=ver.id)
    except Exception as change_err:
        print(f"[!] Timetable publish change detection note: {change_err}")

    return {
        "message": f"Timetable Version {ver.version_number} is now published and active institution-wide. Accessible by faculty and students.",
        "version_number": ver.version_number,
        "change_detection": change_stats
    }

@router.put("/entries/{entry_id}", response_model=TimetableEntryOut)
def update_timetable_entry(
    entry_id: int,
    entry_in: TimetableEntryUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    entry = db.query(TimetableEntry).filter(TimetableEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Timetable entry not found")

    if entry_in.faculty_id is not None:
        entry.faculty_id = entry_in.faculty_id
    if entry_in.room_id is not None:
        entry.room_id = entry_in.room_id
    if entry_in.subject_id is not None:
        entry.subject_id = entry_in.subject_id
    if entry_in.day is not None:
        entry.day = entry_in.day
    if entry_in.period is not None:
        entry.period = entry_in.period
    if entry_in.notes is not None:
        entry.notes = entry_in.notes

    entry.is_ai_generated = False
    db.commit()
    db.refresh(entry)

    return TimetableEntryOut(
        id=entry.id,
        version_id=entry.version_id,
        department_id=entry.department_id,
        class_id=entry.class_id,
        subject_id=entry.subject_id,
        faculty_id=entry.faculty_id,
        room_id=entry.room_id,
        student_group_id=entry.student_group_id,
        day=entry.day,
        period=entry.period,
        is_locked=entry.is_locked,
        is_ai_generated=entry.is_ai_generated,
        activity_type=entry.activity_type,
        notes=entry.notes,
        department_name=entry.department.name if entry.department else None,
        department_code=entry.department.code if entry.department else None,
        class_name=entry.class_section.name if entry.class_section else None,
        subject_code=entry.subject.code if entry.subject else None,
        subject_name=entry.subject.name if entry.subject else None,
        subject_type=entry.subject.subject_type if entry.subject else None,
        is_lab=entry.subject.is_lab if entry.subject else False,
        is_open_elective=entry.subject.is_open_elective if entry.subject else False,
        faculty_name=entry.faculty.name if entry.faculty else None,
        room_number=entry.room.room_number if entry.room else None,
        room_type=entry.room.room_type if entry.room else None,
        group_name=entry.student_group.name if entry.student_group else None,
        created_at=entry.created_at
    )

@router.post("/entries/swap")
def swap_timetable_entries(
    payload: TimetableEntrySwap,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    e1 = db.query(TimetableEntry).filter(TimetableEntry.id == payload.entry_id_1).first()
    e2 = db.query(TimetableEntry).filter(TimetableEntry.id == payload.entry_id_2).first()
    if not e1 or not e2:
        raise HTTPException(status_code=404, detail="One or both timetable entries not found")

    # Swap slots
    e1.day, e2.day = e2.day, e1.day
    e1.period, e2.period = e2.period, e1.period
    e1.is_ai_generated = False
    e2.is_ai_generated = False

    db.commit()
    return {"message": f"Successfully swapped Entry #{e1.id} ({e1.day} P{e1.period}) and Entry #{e2.id} ({e2.day} P{e2.period})."}

