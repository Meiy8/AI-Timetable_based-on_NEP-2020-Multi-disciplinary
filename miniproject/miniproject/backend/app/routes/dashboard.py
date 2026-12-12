from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.academic import Department, ClassSection, Institution
from app.models.faculty import Faculty
from app.models.subject import Subject
from app.models.room import Room
from app.models.fixed_period import FixedPeriod
from app.models.timetable import TimetableVersion, TimetableEntry, ConflictLog

router = APIRouter(prefix="/dashboard", tags=["Dashboard Analytics"])

@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    active_ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
    if not active_ver:
        active_ver = db.query(TimetableVersion).order_by(TimetableVersion.version_number.desc()).first()

    total_depts = db.query(Department).count()
    total_faculty = db.query(Faculty).count()
    total_subjects = db.query(Subject).count()
    total_rooms = db.query(Room).count()
    total_classes = db.query(ClassSection).count()
    total_fixed = db.query(FixedPeriod).count()
    total_versions = db.query(TimetableVersion).count()

    conflicts_count = 0
    soft_score = 0.0
    slots_count = 0
    if active_ver:
        conflicts_count = active_ver.hard_conflicts_count
        soft_score = active_ver.soft_fitness_score
        slots_count = active_ver.total_slots_scheduled

    # Department-wise breakdown for charts
    departments = db.query(Department).all()
    dept_distribution = [
        {
            "code": d.code,
            "name": d.name,
            "faculty": len(d.faculty),
            "subjects": len(d.subjects),
            "classes": len(d.classes)
        } for d in departments
    ]

    # Room type distribution
    rooms = db.query(Room).all()
    room_types = {}
    for r in rooms:
        room_types[r.room_type] = room_types.get(r.room_type, 0) + 1
    room_type_data = [{"type": k, "count": v} for k, v in room_types.items()]

    return {
        "total_departments": total_depts,
        "total_faculty": total_faculty,
        "total_subjects": total_subjects,
        "total_rooms": total_rooms,
        "total_classes": total_classes,
        "total_fixed_periods": total_fixed,
        "total_versions": total_versions,
        "active_version": {
            "id": active_ver.id if active_ver else None,
            "version_number": active_ver.version_number if active_ver else None,
            "title": active_ver.title if active_ver else "No Timetable Generated",
            "hard_conflicts": conflicts_count,
            "soft_fitness_score": soft_score,
            "total_slots": slots_count,
            "created_at": active_ver.created_at if active_ver else None
        } if active_ver else None,
        "department_distribution": dept_distribution,
        "room_distribution": room_type_data
    }
