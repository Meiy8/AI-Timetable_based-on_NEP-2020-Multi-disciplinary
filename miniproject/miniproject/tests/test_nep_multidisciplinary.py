import pytest
from app.ai.constraint_engine import TimetableConstraintEngine

def test_nep_multidisciplinary_elective_clash_avoidance():
    # 2 classes (CSE-A and ECE-A) taking the SAME open elective course (Data Science)
    working_days = ["Monday", "Tuesday"]
    periods_per_day = 4
    departments = [
        {"id": 1, "code": "CSE", "name": "Computer Science"},
        {"id": 2, "code": "ECE", "name": "Electronics"}
    ]
    classes = [
        {"id": 1, "name": "CSE-A", "department_id": 1, "student_strength": 30},
        {"id": 2, "name": "ECE-A", "department_id": 2, "student_strength": 30}
    ]
    faculty = [
        {"id": 1, "name": "Dr. AI", "faculty_id": "F1", "max_periods_per_day": 4, "max_periods_per_week": 10},
        {"id": 2, "name": "Dr. Core", "faculty_id": "F2", "max_periods_per_day": 4, "max_periods_per_week": 10}
    ]
    subjects = [
        {"id": 1, "code": "OE-DS", "name": "Data Science", "department_id": 1, "hours_per_week": 2, "is_lab": False, "consecutive_periods": 1, "required_room_type": "Seminar Hall", "is_open_elective": True, "is_interdisciplinary": True, "is_multidisciplinary": True},
        {"id": 2, "code": "CS-CORE", "name": "Operating Systems", "department_id": 1, "hours_per_week": 2, "is_lab": False, "consecutive_periods": 1, "required_room_type": "Classroom", "is_open_elective": False, "is_interdisciplinary": False, "is_multidisciplinary": False}
    ]
    rooms = [
        {"id": 1, "room_number": "SEMINAR-1", "room_type": "Seminar Hall", "capacity": 100, "is_active": True},
        {"id": 2, "room_number": "C-201", "room_type": "Classroom", "capacity": 50, "is_active": True}
    ]
    course_offerings = [
        {"id": 1, "subject_id": 1, "class_id": None, "faculty_id": 1, "room_id": 1, "is_shared": True},
        {"id": 2, "subject_id": 2, "class_id": 1, "faculty_id": 2, "room_id": 2, "is_shared": False}
    ]
    course_enrollments = [
        {"id": 1, "offering_id": 1, "class_id": 1, "student_group_id": None, "enrolled_count": 30},
        {"id": 2, "offering_id": 1, "class_id": 2, "student_group_id": None, "enrolled_count": 30},
        {"id": 3, "offering_id": 2, "class_id": 1, "student_group_id": None, "enrolled_count": 30}
    ]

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
        fixed_periods=[]
    )

    status, entries, stats = engine.solve()
    assert status in ("OPTIMAL", "FEASIBLE")

    # Find the slots assigned to Data Science
    ds_slots = {(e["day"], e["period"]) for e in entries if e["subject_id"] == 1}
    assert len(ds_slots) == 2 # 2 hours

    # Verify that during Data Science slots, CSE-A is NEVER assigned to CS-CORE
    for e in entries:
        if e["subject_id"] == 2 and e["class_id"] == 1:
            assert (e["day"], e["period"]) not in ds_slots
