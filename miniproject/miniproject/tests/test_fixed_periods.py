import pytest
from app.ai.constraint_engine import TimetableConstraintEngine

def test_fixed_periods_are_never_modified():
    working_days = ["Monday", "Tuesday"]
    periods_per_day = 4
    departments = [{"id": 1, "code": "CSE", "name": "Computer Science"}]
    classes = [{"id": 1, "name": "CSE-A", "department_id": 1, "student_strength": 30}]
    faculty = [{"id": 1, "name": "Dr. A", "faculty_id": "F1", "max_periods_per_day": 4, "max_periods_per_week": 10}]
    subjects = [{"id": 1, "code": "CS101", "name": "DSA", "department_id": 1, "hours_per_week": 2, "is_lab": False, "consecutive_periods": 1, "required_room_type": "Classroom", "is_open_elective": False, "is_interdisciplinary": False, "is_multidisciplinary": False}]
    rooms = [{"id": 1, "room_number": "R101", "room_type": "Classroom", "capacity": 40, "is_active": True}]
    course_offerings = [{"id": 1, "subject_id": 1, "class_id": 1, "faculty_id": 1, "room_id": 1, "is_shared": False}]
    course_enrollments = [{"id": 1, "offering_id": 1, "class_id": 1, "student_group_id": None, "enrolled_count": 30}]
    
    # Define a locked fixed period on Monday Period 1
    fixed_periods = [{
        "id": 100,
        "department_id": 1,
        "class_id": 1,
        "day": "Monday",
        "period": 1,
        "activity_type": "Counselling",
        "subject_id": None,
        "faculty_id": None,
        "room_id": 1,
        "is_locked": True,
        "description": "Fixed Counselling Hour"
    }]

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
        faculty_availabilities=[],
        room_availabilities=[],
        fixed_periods=fixed_periods
    )

    status, entries, stats = engine.solve()
    assert status in ("OPTIMAL", "FEASIBLE")

    # Verify that the fixed period is in entries with is_locked=True
    fixed_entry = [e for e in entries if e["day"] == "Monday" and e["period"] == 1 and e["class_id"] == 1]
    assert len(fixed_entry) == 1
    assert fixed_entry[0]["is_locked"] is True
    assert fixed_entry[0]["activity_type"] == "Counselling"

    # Verify that CS101 was NOT scheduled at Monday Period 1
    cs101_entries = [e for e in entries if e["subject_id"] == 1 and e["is_ai_generated"] is True]
    assert len(cs101_entries) == 2
    for e in cs101_entries:
        assert not (e["day"] == "Monday" and e["period"] == 1)
