import pytest
from app.ai.constraint_engine import TimetableConstraintEngine
from app.ai.conflict_checker import ConflictChecker

def test_hard_constraint_solving():
    # 2 classes, 2 rooms, 2 faculty, 2 subjects
    working_days = ["Monday", "Tuesday"]
    periods_per_day = 4
    departments = [{"id": 1, "code": "CSE", "name": "Computer Science"}]
    classes = [
        {"id": 1, "name": "CSE-A", "department_id": 1, "student_strength": 30},
        {"id": 2, "name": "CSE-B", "department_id": 1, "student_strength": 30}
    ]
    faculty = [
        {"id": 1, "name": "Dr. A", "faculty_id": "F1", "max_periods_per_day": 4, "max_periods_per_week": 10},
        {"id": 2, "name": "Dr. B", "faculty_id": "F2", "max_periods_per_day": 4, "max_periods_per_week": 10}
    ]
    subjects = [
        {"id": 1, "code": "CS101", "name": "DSA", "department_id": 1, "hours_per_week": 2, "is_lab": False, "consecutive_periods": 1, "required_room_type": "Classroom", "is_open_elective": False, "is_interdisciplinary": False, "is_multidisciplinary": False},
        {"id": 2, "code": "CS102", "name": "DBMS", "department_id": 1, "hours_per_week": 2, "is_lab": False, "consecutive_periods": 1, "required_room_type": "Classroom", "is_open_elective": False, "is_interdisciplinary": False, "is_multidisciplinary": False}
    ]
    rooms = [
        {"id": 1, "room_number": "R101", "room_type": "Classroom", "capacity": 40, "is_active": True},
        {"id": 2, "room_number": "R102", "room_type": "Classroom", "capacity": 40, "is_active": True}
    ]
    course_offerings = [
        {"id": 1, "subject_id": 1, "class_id": 1, "faculty_id": 1, "room_id": 1, "is_shared": False},
        {"id": 2, "subject_id": 2, "class_id": 2, "faculty_id": 2, "room_id": 2, "is_shared": False}
    ]
    course_enrollments = [
        {"id": 1, "offering_id": 1, "class_id": 1, "student_group_id": None, "enrolled_count": 30},
        {"id": 2, "offering_id": 2, "class_id": 2, "student_group_id": None, "enrolled_count": 30}
    ]
    fixed_periods = []
    faculty_availabilities = []
    room_availabilities = []

    engine = TimetableConstraintEngine(
        working_days=working_days,
        periods_per_day=periods_per_day,
        departments=departments,
        classes=classes,
        faculty=faculty,
        subjects=subjects,
        rooms=rooms,
        course_offerings=course_offerings,
        course_enrollments=course_enrollments,
        faculty_availabilities=faculty_availabilities,
        room_availabilities=room_availabilities,
        fixed_periods=fixed_periods
    )

    status, entries, stats = engine.solve()
    assert status in ("OPTIMAL", "FEASIBLE")
    assert len(entries) == 4 # 2 hours * 2 offerings = 4 slots total

    # Validate with independent conflict checker
    conflicts, summary = ConflictChecker.check_all_conflicts(
        entries=entries,
        fixed_periods=fixed_periods,
        faculty_availabilities=faculty_availabilities,
        room_availabilities=room_availabilities,
        rooms_dict={r["id"]: r for r in rooms},
        classes_dict={c["id"]: c for c in classes},
        subjects_dict={s["id"]: s for s in subjects},
        faculty_dict={f["id"]: f for f in faculty},
        course_offerings_dict={o["id"]: o for o in course_offerings},
        course_enrollments=course_enrollments
    )
    assert len(conflicts) == 0
