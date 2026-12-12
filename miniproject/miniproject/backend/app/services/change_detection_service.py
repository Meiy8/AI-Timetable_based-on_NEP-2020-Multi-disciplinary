from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.timetable import TimetableVersion, TimetableEntry
from app.models.user import User
from app.models.student import Student
from app.models.faculty import Faculty
from app.services.email_service import EmailService

class TimetableChangeDetector:
    @staticmethod
    def detect_and_notify_changes(
        db: Session,
        new_version_id: int,
        previous_version_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Compares new timetable version with previous published version,
        detects slot differences, identifies affected faculty and students,
        and safely dispatches email notifications respecting user preferences.
        """
        new_version = db.query(TimetableVersion).filter(TimetableVersion.id == new_version_id).first()
        if not new_version:
            return {"error": "New timetable version not found"}

        # If previous_version_id is not specified, locate the preceding published version
        if not previous_version_id:
            prev_ver = db.query(TimetableVersion).filter(
                TimetableVersion.id != new_version_id,
                TimetableVersion.version_number < new_version.version_number
            ).order_by(TimetableVersion.version_number.desc()).first()
            if prev_ver:
                previous_version_id = prev_ver.id

        new_entries = db.query(TimetableEntry).filter(TimetableEntry.version_id == new_version_id).all()
        
        # Build lookup table for previous version: key = (class_id, day, period)
        prev_map: Dict[tuple, TimetableEntry] = {}
        if previous_version_id:
            prev_entries = db.query(TimetableEntry).filter(TimetableEntry.version_id == previous_version_id).all()
            for pe in prev_entries:
                prev_map[(pe.class_id, pe.day, pe.period)] = pe

        changed_entries: List[Dict[str, Any]] = []
        affected_faculty_ids = set()
        affected_class_ids = set()

        for ne in new_entries:
            key = (ne.class_id, ne.day, ne.period)
            pe = prev_map.get(key)
            
            is_changed = False
            notes = "Scheduled"
            
            if pe:
                diffs = []
                if pe.faculty_id != ne.faculty_id:
                    diffs.append("Faculty instructor reassigned")
                    if pe.faculty_id:
                        affected_faculty_ids.add(pe.faculty_id)
                if pe.room_id != ne.room_id:
                    diffs.append("Classroom relocated")
                if pe.subject_id != ne.subject_id:
                    diffs.append("Subject altered")
                if pe.activity_type != ne.activity_type:
                    diffs.append("Session format modified")

                if diffs:
                    is_changed = True
                    notes = ", ".join(diffs)
            else:
                # New slot in schedule
                is_changed = True
                notes = "New class period scheduled"

            if is_changed:
                if ne.faculty_id:
                    affected_faculty_ids.add(ne.faculty_id)
                affected_class_ids.add(ne.class_id)

                changed_entries.append({
                    "entry_id": ne.id,
                    "class_id": ne.class_id,
                    "class_name": ne.class_section.name if ne.class_section else f"Class {ne.class_id}",
                    "faculty_id": ne.faculty_id,
                    "faculty_name": ne.faculty.name if ne.faculty else "Faculty Assigned",
                    "subject_name": ne.subject.name if ne.subject else "Subject",
                    "room_name": ne.room.room_number if ne.room else "TBA",
                    "day": ne.day,
                    "period": ne.period,
                    "notes": notes
                })

        # Notify affected faculty members
        notifications_sent = 0
        faculty_notified = 0
        for fac_id in affected_faculty_ids:
            fac_user = db.query(User).filter(
                (User.faculty_id == fac_id) |
                (User.email.in_(db.query(Faculty.email).filter(Faculty.id == fac_id)))
            ).first()

            if fac_user:
                fac_changes = [c for c in changed_entries if c["faculty_id"] == fac_id]
                if fac_changes:
                    res = EmailService.send_timetable_change_notification(
                        db=db,
                        user=fac_user,
                        role="faculty",
                        version_number=new_version.version_number,
                        changes=fac_changes
                    )
                    if res:
                        notifications_sent += 1
                        faculty_notified += 1

        # Notify affected students
        students_notified = 0
        for cls_id in affected_class_ids:
            class_changes = [c for c in changed_entries if c["class_id"] == cls_id]
            # Find students in this class
            class_students = db.query(Student).filter(Student.class_id == cls_id).all()
            for stud in class_students:
                stud_user = db.query(User).filter(
                    (User.student_id == stud.id) |
                    (User.email == stud.email)
                ).first()
                if stud_user and class_changes:
                    # Sanitize notes for students (hide private reasons if any)
                    sanitized_changes = [{
                        "day": c["day"],
                        "period": c["period"],
                        "subject_name": c["subject_name"],
                        "room_name": c["room_name"],
                        "faculty_name": c["faculty_name"],
                        "notes": "Class period updated" if "leave" in c["notes"].lower() else c["notes"]
                    } for c in class_changes]

                    res = EmailService.send_timetable_change_notification(
                        db=db,
                        user=stud_user,
                        role="student",
                        version_number=new_version.version_number,
                        changes=sanitized_changes
                    )
                    if res:
                        notifications_sent += 1
                        students_notified += 1

        return {
            "version_number": new_version.version_number,
            "total_changed_slots": len(changed_entries),
            "affected_faculty_count": len(affected_faculty_ids),
            "affected_classes_count": len(affected_class_ids),
            "faculty_notified": faculty_notified,
            "students_notified": students_notified,
            "total_notifications_dispatched": notifications_sent
        }
