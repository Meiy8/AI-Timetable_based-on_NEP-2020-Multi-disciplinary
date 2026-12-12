import pytest
from app.database.session import SessionLocal
from app.models.timetable import TimetableVersion, TimetableEntry
from app.models.faculty import Faculty
from app.models.student import Student
from app.models.user import User
from app.models.notification import UserEmailSetting, NotificationLog
from app.services.change_detection_service import TimetableChangeDetector

def test_timetable_change_detection_identifies_affected_users():
    db = SessionLocal()
    try:
        # 1. Fetch active version and copy entries into a new test version with a modified faculty assignment
        active_ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
        if not active_ver:
            active_ver = db.query(TimetableVersion).first()

        new_ver = TimetableVersion(
            version_number=active_ver.version_number + 10,
            title="Test Updated Timetable for Change Detection",
            is_active=False,
            is_published=False
        )
        db.add(new_ver)
        db.flush()

        active_entries = db.query(TimetableEntry).filter(TimetableEntry.version_id == active_ver.id).limit(10).all()
        assert len(active_entries) > 0

        # Clone entries to new_ver, modifying one slot's faculty assignment
        for idx, e in enumerate(active_entries):
            new_fac_id = e.faculty_id
            if idx == 0:
                # Displace faculty to faculty ID 2
                new_fac_id = 2 if e.faculty_id != 2 else 1

            clone = TimetableEntry(
                version_id=new_ver.id,
                department_id=e.department_id,
                class_id=e.class_id,
                subject_id=e.subject_id,
                faculty_id=new_fac_id,
                room_id=e.room_id,
                student_group_id=e.student_group_id,
                day=e.day,
                period=e.period,
                activity_type=e.activity_type,
                notes="Reassigned slot" if idx == 0 else e.notes
            )
            db.add(clone)
        db.commit()

        # 2. Run change detector
        result = TimetableChangeDetector.detect_and_notify_changes(
            db=db,
            new_version_id=new_ver.id,
            previous_version_id=active_ver.id
        )

        assert result["version_number"] == new_ver.version_number
        assert result["total_changed_slots"] >= 1
        assert result["affected_classes_count"] >= 1
        assert "affected_faculty_count" in result
    finally:
        db.close()

def test_notification_preference_suppression():
    """Verify that users who disable timetable change notifications are not emailed."""
    db = SessionLocal()
    try:
        # Find a faculty user and disable timetable notifications
        fac_user = db.query(User).filter(User.role == "faculty").first()
        setting = db.query(UserEmailSetting).filter(UserEmailSetting.user_id == fac_user.id).first()
        if not setting:
            setting = UserEmailSetting(user_id=fac_user.id, email=fac_user.email, is_verified=True)
            db.add(setting)

        setting.notify_timetable_changes = False
        db.commit()

        # Count logs before
        logs_before = db.query(NotificationLog).filter(
            NotificationLog.user_id == fac_user.id,
            NotificationLog.event_type == "TIMETABLE_PUBLISHED"
        ).count()

        # Trigger notification
        from app.services.email_service import EmailService
        res = EmailService.send_timetable_change_notification(
            db=db,
            user=fac_user,
            role="faculty",
            version_number=999,
            changes=[{"day": "Monday", "period": 1, "subject_name": "Test", "notes": "Test"}]
        )

        # Must return None because preference was disabled
        assert res is None
        logs_after = db.query(NotificationLog).filter(
            NotificationLog.user_id == fac_user.id,
            NotificationLog.event_type == "TIMETABLE_PUBLISHED"
        ).count()
        assert logs_after == logs_before

        # Restore preference
        setting.notify_timetable_changes = True
        db.commit()
    finally:
        db.close()
