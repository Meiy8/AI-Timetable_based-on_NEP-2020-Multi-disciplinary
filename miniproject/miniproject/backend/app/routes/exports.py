from fastapi import APIRouter, Depends, HTTPException, Response, Query
from sqlalchemy.orm import Session
from typing import Optional
from collections import defaultdict
from app.database.session import get_db
from app.models.timetable import TimetableVersion, TimetableEntry
from app.models.academic import Institution, ClassSection, Department
from app.models.faculty import Faculty
from app.models.room import Room
from app.services.export_service import TimetableExportService

router = APIRouter(prefix="/timetable/export", tags=["Timetable Exports"])

SLOT_TIME_MAP = {
    1: "09:00 - 09:50",
    2: "09:50 - 10:40",
    3: "10:50 - 11:40",
    4: "11:40 - 12:30",
    5: "13:20 - 14:10",
    6: "14:10 - 15:00",
    7: "15:10 - 16:00",
    8: "16:00 - 16:50",
}

def resolve_target_version(db: Session, version_id: Optional[int]) -> TimetableVersion:
    if version_id:
        ver = db.query(TimetableVersion).filter(TimetableVersion.id == version_id).first()
        if ver:
            return ver
    # Default to active or published version
    ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
    if not ver:
        ver = db.query(TimetableVersion).order_by(TimetableVersion.version_number.desc()).first()
    if not ver:
        raise HTTPException(status_code=404, detail="No timetable version found to export")
    return ver

def get_grid_matrix(db: Session, version_id: int, class_id: Optional[int] = None, faculty_id: Optional[int] = None, room_id: Optional[int] = None):
    inst = db.query(Institution).first()
    working_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"][:(inst.working_days if inst else 6)]
    periods_per_day = inst.periods_per_day if inst else 8

    q = db.query(TimetableEntry).filter(TimetableEntry.version_id == version_id)
    title_suffix = "Master Timetable"

    if class_id:
        cls = db.query(ClassSection).filter(ClassSection.id == class_id).first()
        q = q.filter(TimetableEntry.class_id == class_id)
        if cls:
            title_suffix = f"Class Timetable - {cls.name}"
    elif faculty_id:
        fac = db.query(Faculty).filter(Faculty.id == faculty_id).first()
        q = q.filter(TimetableEntry.faculty_id == faculty_id)
        if fac:
            title_suffix = f"Faculty Timetable - {fac.name}"
    elif room_id:
        rm = db.query(Room).filter(Room.id == room_id).first()
        q = q.filter(TimetableEntry.room_id == room_id)
        if rm:
            title_suffix = f"Room Timetable - {rm.room_number}"

    entries = q.all()
    grid_data = defaultdict(dict)
    for e in entries:
        grid_data[e.day][e.period] = {
            "subject_code": e.subject.code if e.subject else "",
            "subject_name": e.subject.name if e.subject else "",
            "faculty_name": e.faculty.name if e.faculty else "",
            "room_number": e.room.room_number if e.room else "",
            "is_locked": e.is_locked,
            "is_lab": e.subject.is_lab if e.subject else False,
            "is_open_elective": e.subject.is_open_elective if e.subject else False
        }

    return title_suffix, working_days, periods_per_day, grid_data

def get_daily_entries(db: Session, version_id: int, day: str, class_id: Optional[int] = None, faculty_id: Optional[int] = None, room_id: Optional[int] = None):
    q = db.query(TimetableEntry).filter(
        TimetableEntry.version_id == version_id,
        TimetableEntry.day == day
    ).order_by(TimetableEntry.period.asc())

    title_suffix = "Master Timetable"

    if class_id:
        cls = db.query(ClassSection).filter(ClassSection.id == class_id).first()
        q = q.filter(TimetableEntry.class_id == class_id)
        if cls:
            title_suffix = f"Class Schedule - {cls.name}"
    elif faculty_id:
        fac = db.query(Faculty).filter(Faculty.id == faculty_id).first()
        q = q.filter(TimetableEntry.faculty_id == faculty_id)
        if fac:
            title_suffix = f"Faculty Schedule - {fac.name}"
    elif room_id:
        rm = db.query(Room).filter(Room.id == room_id).first()
        q = q.filter(TimetableEntry.room_id == room_id)
        if rm:
            title_suffix = f"Room Schedule - {rm.room_number}"

    entries = q.all()
    result = []
    for e in entries:
        result.append({
            "period": e.period,
            "time": SLOT_TIME_MAP.get(e.period, f"Period {e.period}"),
            "subject_code": e.subject.code if e.subject else "",
            "subject_name": e.subject.name if e.subject else "",
            "faculty_name": e.faculty.name if e.faculty else "",
            "room_number": e.room.room_number if e.room else "",
            "class_name": e.class_section.name if e.class_section else "",
            "is_locked": e.is_locked,
            "is_lab": e.subject.is_lab if e.subject else False
        })
    return title_suffix, result

def parse_optional_int(val: Optional[str]) -> Optional[int]:
    if val is None or val == "" or val == "undefined" or val == "null":
        return None
    try:
        return int(val)
    except ValueError:
        return None

@router.get("/pdf")
def export_pdf(
    version_id: Optional[str] = None,
    class_id: Optional[str] = None,
    faculty_id: Optional[str] = None,
    room_id: Optional[str] = None,
    day: Optional[str] = None,
    db: Session = Depends(get_db)
):
    v_id = parse_optional_int(version_id)
    c_id = parse_optional_int(class_id)
    f_id = parse_optional_int(faculty_id)
    r_id = parse_optional_int(room_id)
    clean_day = day if day and day != "undefined" and day != "null" and day.strip() else None

    ver = resolve_target_version(db, v_id)

    if clean_day:
        # Export Daily Schedule PDF
        title, daily_entries = get_daily_entries(db, ver.id, clean_day, c_id, f_id, r_id)
        pdf_bytes = TimetableExportService.generate_daily_pdf_timetable(
            title=f"NITAS - {title}",
            day=clean_day,
            daily_entries=daily_entries
        )
        filename = f"{title.lower().replace(' ', '_')}_{clean_day.lower()}.pdf"
    else:
        # Export Weekly Schedule PDF
        title, working_days, periods_per_day, grid_data = get_grid_matrix(db, ver.id, c_id, f_id, r_id)
        pdf_bytes = TimetableExportService.generate_pdf_timetable(
            title=f"NITAS - {title}",
            working_days=working_days,
            periods_per_day=periods_per_day,
            grid_data=grid_data
        )
        filename = f"{title.lower().replace(' ', '_')}_weekly.pdf"

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename={filename}",
            "Access-Control-Expose-Headers": "Content-Disposition"
        }
    )

@router.get("/excel")
def export_excel(
    version_id: Optional[str] = None,
    class_id: Optional[str] = None,
    faculty_id: Optional[str] = None,
    room_id: Optional[str] = None,
    day: Optional[str] = None,
    db: Session = Depends(get_db)
):
    v_id = parse_optional_int(version_id)
    c_id = parse_optional_int(class_id)
    f_id = parse_optional_int(faculty_id)
    r_id = parse_optional_int(room_id)
    clean_day = day if day and day != "undefined" and day != "null" and day.strip() else None

    ver = resolve_target_version(db, v_id)

    if clean_day:
        # Export Daily Schedule Excel
        title, daily_entries = get_daily_entries(db, ver.id, clean_day, c_id, f_id, r_id)
        excel_bytes = TimetableExportService.generate_daily_excel_timetable(
            title=f"NITAS - {title}",
            day=clean_day,
            daily_entries=daily_entries
        )
        filename = f"{title.lower().replace(' ', '_')}_{clean_day.lower()}.xlsx"
    else:
        # Export Weekly Schedule Excel
        title, working_days, periods_per_day, grid_data = get_grid_matrix(db, ver.id, c_id, f_id, r_id)
        excel_bytes = TimetableExportService.generate_excel_timetable(
            title=f"NITAS - {title}",
            working_days=working_days,
            periods_per_day=periods_per_day,
            grid_data=grid_data
        )
        filename = f"{title.lower().replace(' ', '_')}_weekly.xlsx"

    return Response(
        content=excel_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f"attachment; filename={filename}",
            "Access-Control-Expose-Headers": "Content-Disposition"
        }
    )

