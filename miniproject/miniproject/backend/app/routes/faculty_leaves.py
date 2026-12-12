import json
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.faculty import Faculty, FacultyLeave, FacultyAvailability
from app.models.timetable import TimetableVersion, TimetableEntry
from app.models.academic import Institution, Department, ClassSection
from app.models.room import Room, RoomAvailability
from app.models.subject import Subject, CourseOffering, CourseEnrollment
from app.models.fixed_period import FixedPeriod
from app.models.user import User
from app.schemas.faculty import FacultyLeaveCreate, FacultyLeaveOut, ManualAssignRequest
from app.services.auth_service import require_admin, require_faculty_or_admin, get_current_user
from app.ai.faculty_replacement import FacultyReplacementEngine
from app.ai.optimizer import TimetablePartialRegenerator
from app.models.student import Student
from app.services.email_service import EmailService

router = APIRouter(prefix="/faculty-leaves", tags=["Faculty Leaves & AI Replacement"])

def infer_day_name(date_str: str) -> str:
    """Infers day name from YYYY-MM-DD or DD/MM/YYYY string."""
    formats = ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"]
    for fmt in formats:
        try:
            dt = datetime.strptime(date_str.strip(), fmt)
            return dt.strftime("%A")
        except ValueError:
            continue
    return "Monday" # Fallback

@router.post("", response_model=FacultyLeaveOut)
def submit_faculty_leave(
    leave_in: FacultyLeaveCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_faculty_or_admin)
):
    faculty = None
    if current_user.role == "faculty":
        if current_user.faculty_id:
            faculty = db.query(Faculty).filter(Faculty.id == current_user.faculty_id).first()
        if not faculty:
            faculty = db.query(Faculty).filter(Faculty.email == current_user.email).first()
        if not faculty:
            raise HTTPException(status_code=400, detail="Logged in faculty profile not found.")
    else:
        # Admin submitting or fallback
        faculty = db.query(Faculty).first()

    day = leave_in.day or infer_day_name(leave_in.leave_date)
    period_start = 1 if leave_in.is_full_day else (leave_in.period_start or 1)
    period_end = 8 if leave_in.is_full_day else (leave_in.period_end or 8)

    # Run AI Faculty Replacement Engine to evaluate affected periods & select optimal replacement
    eval_res = FacultyReplacementEngine.evaluate_replacement(
        db=db,
        faculty_id=faculty.id,
        day=day,
        period_start=period_start,
        period_end=period_end,
        is_full_day=leave_in.is_full_day
    )

    affected_entries = eval_res.get("affected_entries", [])
    suggested = eval_res.get("suggested_replacement")
    ai_explanation = eval_res.get("ai_explanation", "")

    periods_str = "All (Full Day)" if leave_in.is_full_day else f"{period_start}–{period_end}"
    if affected_entries:
        periods_str = ", ".join(f"P{ae['period']}" for ae in affected_entries)

    leave_obj = FacultyLeave(
        faculty_id=faculty.id,
        leave_date=leave_in.leave_date,
        day=day,
        is_full_day=leave_in.is_full_day,
        start_time=leave_in.start_time or "09:00 AM",
        end_time=leave_in.end_time or "05:00 PM",
        period_start=period_start,
        period_end=period_end,
        periods_affected=periods_str,
        reason=leave_in.reason or "Personal leave / Academic duty",
        status="PENDING",
        suggested_replacement_faculty_id=suggested["faculty_id"] if suggested else None,
        suggested_replacement_name=suggested["name"] if suggested else None,
        ai_explanation=ai_explanation,
        affected_entries_json=json.dumps(affected_entries)
    )
    db.add(leave_obj)
    db.commit()
    db.refresh(leave_obj)

    # Automated Email Alert to Admins
    try:
        admins = db.query(User).filter(User.role == "admin").all()
        for adm in admins:
            EmailService.send_leave_submitted_alert_to_admin(
                db=db,
                admin_user=adm,
                faculty_name=faculty.name,
                department_name=faculty.department.name if faculty.department else "",
                leave_date=leave_obj.leave_date,
                day=leave_obj.day,
                periods_str=leave_obj.periods_affected or "All",
                reason=leave_obj.reason,
                suggested_replacement=leave_obj.suggested_replacement_name
            )
    except Exception as em_err:
        print(f"[!] Notification dispatch notice: {em_err}")

    return FacultyLeaveOut(
        id=leave_obj.id,
        faculty_id=leave_obj.faculty_id,
        faculty_name=faculty.name,
        department_name=faculty.department.name if faculty.department else "",
        leave_date=leave_obj.leave_date,
        day=leave_obj.day,
        is_full_day=leave_obj.is_full_day,
        start_time=leave_obj.start_time,
        end_time=leave_obj.end_time,
        period_start=leave_obj.period_start,
        period_end=leave_obj.period_end,
        periods_affected=leave_obj.periods_affected,
        reason=leave_obj.reason,
        status=leave_obj.status,
        suggested_replacement_faculty_id=leave_obj.suggested_replacement_faculty_id,
        suggested_replacement_name=leave_obj.suggested_replacement_name,
        ai_explanation=leave_obj.ai_explanation,
        affected_entries_json=leave_obj.affected_entries_json,
        created_at=leave_obj.created_at,
        resolved_at=leave_obj.resolved_at,
        resolved_by=leave_obj.resolved_by
    )

@router.get("", response_model=List[FacultyLeaveOut])
def get_faculty_leaves(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    q = db.query(FacultyLeave)
    if current_user.role == "faculty":
        # Scoped to own leaves
        fac_id = current_user.faculty_id
        if not fac_id:
            fac = db.query(Faculty).filter(Faculty.email == current_user.email).first()
            fac_id = fac.id if fac else 0
        q = q.filter(FacultyLeave.faculty_id == fac_id)
    
    if status:
        q = q.filter(FacultyLeave.status == status)

    leaves = q.order_by(FacultyLeave.created_at.desc()).all()
    results = []
    for l in leaves:
        results.append(FacultyLeaveOut(
            id=l.id,
            faculty_id=l.faculty_id,
            faculty_name=l.faculty.name if l.faculty else "",
            department_name=l.faculty.department.name if l.faculty and l.faculty.department else "",
            leave_date=l.leave_date,
            day=l.day,
            is_full_day=l.is_full_day,
            start_time=l.start_time,
            end_time=l.end_time,
            period_start=l.period_start,
            period_end=l.period_end,
            periods_affected=l.periods_affected,
            reason=l.reason,
            status=l.status,
            suggested_replacement_faculty_id=l.suggested_replacement_faculty_id,
            suggested_replacement_name=l.suggested_replacement_name,
            ai_explanation=l.ai_explanation,
            affected_entries_json=l.affected_entries_json,
            created_at=l.created_at,
            resolved_at=l.resolved_at,
            resolved_by=l.resolved_by
        ))
    return results

@router.get("/pending", response_model=List[FacultyLeaveOut])
def get_pending_leaves(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    leaves = db.query(FacultyLeave).filter(FacultyLeave.status == "PENDING").order_by(FacultyLeave.created_at.desc()).all()
    return [
        FacultyLeaveOut(
            id=l.id,
            faculty_id=l.faculty_id,
            faculty_name=l.faculty.name if l.faculty else "",
            department_name=l.faculty.department.name if l.faculty and l.faculty.department else "",
            leave_date=l.leave_date,
            day=l.day,
            is_full_day=l.is_full_day,
            start_time=l.start_time,
            end_time=l.end_time,
            period_start=l.period_start,
            period_end=l.period_end,
            periods_affected=l.periods_affected,
            reason=l.reason,
            status=l.status,
            suggested_replacement_faculty_id=l.suggested_replacement_faculty_id,
            suggested_replacement_name=l.suggested_replacement_name,
            ai_explanation=l.ai_explanation,
            affected_entries_json=l.affected_entries_json,
            created_at=l.created_at,
            resolved_at=l.resolved_at,
            resolved_by=l.resolved_by
        ) for l in leaves
    ]

@router.get("/{leave_id}/affected-classes")
def get_leave_affected_classes(leave_id: int, db: Session = Depends(get_db)):
    leave = db.query(FacultyLeave).filter(FacultyLeave.id == leave_id).first()
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")

    entries = []
    if leave.affected_entries_json:
        try:
            entries = json.loads(leave.affected_entries_json)
        except Exception:
            entries = []

    return {
        "leave_id": leave.id,
        "faculty_name": leave.faculty.name if leave.faculty else "",
        "leave_date": leave.leave_date,
        "day": leave.day,
        "affected_count": len(entries),
        "affected_classes": entries
    }

@router.get("/{leave_id}/eligible-replacements")
def get_eligible_replacements(leave_id: int, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    leave = db.query(FacultyLeave).filter(FacultyLeave.id == leave_id).first()
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")

    eval_res = FacultyReplacementEngine.evaluate_replacement(
        db=db,
        faculty_id=leave.faculty_id,
        day=leave.day,
        period_start=leave.period_start,
        period_end=leave.period_end,
        is_full_day=leave.is_full_day
    )
    return {
        "leave_id": leave.id,
        "suggested": eval_res.get("suggested_replacement"),
        "candidates": eval_res.get("eligible_candidates", []),
        "explanation": eval_res.get("ai_explanation")
    }

@router.post("/{leave_id}/accept")
def accept_ai_replacement(
    leave_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    leave = db.query(FacultyLeave).filter(FacultyLeave.id == leave_id).first()
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")

    if not leave.suggested_replacement_faculty_id:
        raise HTTPException(status_code=400, detail="No AI suggested replacement is attached to this leave.")

    # Re-verify affected entries from active timetable
    ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
    if not ver:
        raise HTTPException(status_code=400, detail="No active timetable found to update.")

    target_periods = list(range(1, 9)) if leave.is_full_day else list(range(leave.period_start, leave.period_end + 1))
    entries = db.query(TimetableEntry).filter(
        TimetableEntry.version_id == ver.id,
        TimetableEntry.faculty_id == leave.faculty_id,
        TimetableEntry.day == leave.day,
        TimetableEntry.period.in_(target_periods)
    ).all()

    replacement_fac = db.query(Faculty).filter(Faculty.id == leave.suggested_replacement_faculty_id).first()
    rep_name = replacement_fac.name if replacement_fac else "Replacement Faculty"

    for e in entries:
        e.faculty_id = leave.suggested_replacement_faculty_id
        e.notes = f"Covering for {leave.faculty.name if leave.faculty else 'Faculty'} ({leave.leave_date})"

    leave.status = "APPROVED_REPLACEMENT"
    leave.resolved_at = datetime.utcnow()
    leave.resolved_by = f"{current_user.full_name} (Admin Approved AI Replacement)"

    db.commit()

    # Automated Notifications to Faculty and Assigned Substitute
    try:
        fac_user = db.query(User).filter(
            (User.faculty_id == leave.faculty_id) |
            (User.email == (leave.faculty.email if leave.faculty else ""))
        ).first()
        if fac_user:
            EmailService.send_leave_decision_to_faculty(
                db=db,
                faculty_user=fac_user,
                faculty_name=leave.faculty.name if leave.faculty else "Faculty",
                leave_date=leave.leave_date,
                status="APPROVED_REPLACEMENT",
                replacement_name=rep_name,
                admin_notes=leave.resolved_by
            )

        if replacement_fac:
            sub_user = db.query(User).filter(
                (User.faculty_id == replacement_fac.id) |
                (User.email == replacement_fac.email)
            ).first()
            if sub_user and entries:
                first_e = entries[0]
                EmailService.send_replacement_assignment_to_faculty(
                    db=db,
                    substitute_user=sub_user,
                    substitute_name=replacement_fac.name,
                    original_faculty_name=leave.faculty.name if leave.faculty else "Faculty",
                    leave_date=leave.leave_date,
                    day=leave.day,
                    periods_str=leave.periods_affected or ", ".join(f"P{e.period}" for e in entries),
                    subject_name=first_e.subject.name if first_e.subject else "Class Session",
                    class_name=first_e.class_section.name if first_e.class_section else "Class",
                    room_name=first_e.room.room_number if first_e.room else "TBA"
                )
    except Exception as e_notif:
        print(f"[!] Leave acceptance notification notice: {e_notif}")
    return {
        "success": True,
        "message": f"Successfully assigned AI suggested replacement {rep_name} for {len(entries)} affected classes.",
        "assigned_faculty": rep_name,
        "updated_slots_count": len(entries)
    }

@router.post("/{leave_id}/assign-manual")
def assign_manual_replacement(
    leave_id: int,
    payload: ManualAssignRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    leave = db.query(FacultyLeave).filter(FacultyLeave.id == leave_id).first()
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")

    new_fac = db.query(Faculty).filter(Faculty.id == payload.replacement_faculty_id).first()
    if not new_fac:
        raise HTTPException(status_code=404, detail="Selected replacement faculty not found")

    ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
    if not ver:
        raise HTTPException(status_code=400, detail="No active timetable found to update.")

    target_periods = list(range(1, 9)) if leave.is_full_day else list(range(leave.period_start, leave.period_end + 1))
    entries = db.query(TimetableEntry).filter(
        TimetableEntry.version_id == ver.id,
        TimetableEntry.faculty_id == leave.faculty_id,
        TimetableEntry.day == leave.day,
        TimetableEntry.period.in_(target_periods)
    ).all()

    for e in entries:
        e.faculty_id = new_fac.id
        e.notes = f"Manually assigned covering for {leave.faculty.name if leave.faculty else 'Faculty'} ({leave.leave_date})"

    leave.status = "MANUAL_ASSIGNED"
    leave.suggested_replacement_faculty_id = new_fac.id
    leave.suggested_replacement_name = new_fac.name
    leave.resolved_at = datetime.utcnow()
    leave.resolved_by = f"{current_user.full_name} (Admin Manually Assigned {new_fac.name})"

    db.commit()

    # Automated Notifications to Faculty and Assigned Substitute
    try:
        fac_user = db.query(User).filter(
            (User.faculty_id == leave.faculty_id) |
            (User.email == (leave.faculty.email if leave.faculty else ""))
        ).first()
        if fac_user:
            EmailService.send_leave_decision_to_faculty(
                db=db,
                faculty_user=fac_user,
                faculty_name=leave.faculty.name if leave.faculty else "Faculty",
                leave_date=leave.leave_date,
                status="MANUAL_ASSIGNED",
                replacement_name=new_fac.name,
                admin_notes=leave.resolved_by
            )

        sub_user = db.query(User).filter(
            (User.faculty_id == new_fac.id) |
            (User.email == new_fac.email)
        ).first()
        if sub_user and entries:
            first_e = entries[0]
            EmailService.send_replacement_assignment_to_faculty(
                db=db,
                substitute_user=sub_user,
                substitute_name=new_fac.name,
                original_faculty_name=leave.faculty.name if leave.faculty else "Faculty",
                leave_date=leave.leave_date,
                day=leave.day,
                periods_str=leave.periods_affected or ", ".join(f"P{e.period}" for e in entries),
                subject_name=first_e.subject.name if first_e.subject else "Class Session",
                class_name=first_e.class_section.name if first_e.class_section else "Class",
                room_name=first_e.room.room_number if first_e.room else "TBA"
            )
    except Exception as e_manual_notif:
        print(f"[!] Manual assignment notification notice: {e_manual_notif}")
    return {
        "success": True,
        "message": f"Successfully manually assigned {new_fac.name} for {len(entries)} affected classes.",
        "assigned_faculty": new_fac.name,
        "updated_slots_count": len(entries)
    }

@router.post("/{leave_id}/regenerate")
def regenerate_affected_periods(
    leave_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    leave = db.query(FacultyLeave).filter(FacultyLeave.id == leave_id).first()
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")

    active_ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
    if not active_ver:
        raise HTTPException(status_code=400, detail="No active master timetable found to regenerate.")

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

    inst = db.query(Institution).first()
    working_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"][:(inst.working_days if inst else 6)]
    periods_per_day = inst.periods_per_day if inst else 8

    all_academic_data = {
        "working_days": working_days,
        "periods_per_day": periods_per_day,
        "departments": [{"id": d.id, "code": d.code, "name": d.name} for d in db.query(Department).all()],
        "classes": [{"id": c.id, "name": c.name, "department_id": c.department_id, "student_strength": c.student_strength} for c in db.query(ClassSection).all()],
        "faculty": [{"id": f.id, "name": f.name, "faculty_id": f.faculty_id, "max_periods_per_day": f.max_periods_per_day, "max_periods_per_week": f.max_periods_per_week} for f in db.query(Faculty).filter(Faculty.is_active == True).all()],
        "subjects": [{
            "id": s.id, "code": s.code, "name": s.name, "department_id": s.department_id,
            "hours_per_week": s.hours_per_week, "is_lab": s.is_lab, "consecutive_periods": s.consecutive_periods,
            "required_room_type": s.required_room_type, "is_open_elective": s.is_open_elective,
            "is_interdisciplinary": s.is_interdisciplinary, "is_multidisciplinary": s.is_multidisciplinary
        } for s in db.query(Subject).all()],
        "rooms": [{"id": r.id, "room_number": r.room_number, "room_type": r.room_type, "capacity": r.capacity, "is_active": r.is_active} for r in db.query(Room).filter(Room.is_active == True).all()],
        "course_offerings": [{"id": o.id, "subject_id": o.subject_id, "class_id": o.class_id, "faculty_id": o.faculty_id, "room_id": o.room_id, "is_shared": o.is_shared} for o in db.query(CourseOffering).all()],
        "course_enrollments": [{"id": e.id, "offering_id": e.offering_id, "class_id": e.class_id, "student_group_id": e.student_group_id, "enrolled_count": e.enrolled_count} for e in db.query(CourseEnrollment).all()],
        "faculty_availabilities": [{"faculty_id": fa.faculty_id, "day": fa.day, "period": fa.period, "is_available": fa.is_available, "is_preferred": fa.is_preferred} for fa in db.query(FacultyAvailability).all()],
        "room_availabilities": [{"room_id": ra.room_id, "day": ra.day, "period": ra.period, "is_available": ra.is_available} for ra in db.query(RoomAvailability).all()],
        "fixed_periods": [{
            "id": fp.id, "department_id": fp.department_id, "class_id": fp.class_id, "day": fp.day, "period": fp.period,
            "activity_type": fp.activity_type, "subject_id": fp.subject_id, "faculty_id": fp.faculty_id,
            "room_id": fp.room_id, "student_group_id": fp.student_group_id, "description": fp.description, "is_locked": fp.is_locked
        } for fp in db.query(FixedPeriod).filter(FixedPeriod.is_locked == True).all()],
        "soft_weights": None
    }

    success, new_entries, opt_stats = TimetablePartialRegenerator.regenerate_minimal_churn(
        current_entries=current_entries,
        affected_faculty_id=leave.faculty_id,
        unavailable_day=leave.day,
        unavailable_period=leave.period_start,
        all_academic_data=all_academic_data
    )

    if not success:
        raise HTTPException(status_code=400, detail="Partial regeneration failed to find a feasible solution.")

    # Archive previous active and create new published version
    db.query(TimetableVersion).filter(TimetableVersion.is_active == True).update({"is_active": False})
    last_ver = db.query(TimetableVersion).order_by(TimetableVersion.version_number.desc()).first()
    next_ver_num = (last_ver.version_number + 1) if last_ver else 1

    new_version = TimetableVersion(
        version_number=next_ver_num,
        title=f"Regenerated Schedule (v{next_ver_num})",
        description=f"Automated regeneration for faculty leave of {leave.faculty.name if leave.faculty else 'Faculty'} on {leave.day}",
        is_active=True,
        is_approved=True,
        is_published=True,
        approved_at=datetime.utcnow(),
        published_at=datetime.utcnow(),
        approved_by=current_user.full_name,
        published_by=current_user.full_name,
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

    leave.status = "REGENERATED"
    leave.resolved_at = datetime.utcnow()
    leave.resolved_by = f"{current_user.full_name} (Admin Triggered Partial Regeneration)"

    db.commit()
    return {
        "success": True,
        "message": f"Successfully regenerated schedule. New active Version {new_version.version_number} published.",
        "version_number": new_version.version_number
    }

@router.post("/{leave_id}/reject")
def reject_faculty_leave(
    leave_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    leave = db.query(FacultyLeave).filter(FacultyLeave.id == leave_id).first()
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")

    leave.status = "REJECTED"
    leave.resolved_at = datetime.utcnow()
    leave.resolved_by = f"{current_user.full_name} (Admin Rejected)"
    db.commit()

    # Automated Rejection Notification to Faculty
    try:
        fac_user = db.query(User).filter(
            (User.faculty_id == leave.faculty_id) |
            (User.email == (leave.faculty.email if leave.faculty else ""))
        ).first()
        if fac_user:
            EmailService.send_leave_decision_to_faculty(
                db=db,
                faculty_user=fac_user,
                faculty_name=leave.faculty.name if leave.faculty else "Faculty",
                leave_date=leave.leave_date,
                status="REJECTED",
                admin_notes=leave.resolved_by
            )
    except Exception as e_rej_notif:
        print(f"[!] Leave rejection notification notice: {e_rej_notif}")
    return {"message": "Leave request rejected."}
