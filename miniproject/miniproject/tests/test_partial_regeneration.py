import pytest
from app.ai.optimizer import TimetablePartialRegenerator

def test_partial_regeneration_preserves_unaffected_slots():
    working_days = ["Monday", "Tuesday"]
    periods_per_day = 4
    departments = [{"id": 1, "code": "CSE", "name": "Computer Science"}]
    classes = [{"id": 1, "name": "CSE-A", "department_id": 1, "student_strength": 30}]
    faculty = [
        {"id": 1, "name": "Dr. A", "faculty_id": "F1", "max_periods_per_day": 4, "max_periods_per_week": 10},
        {"id": 2, "name": "Dr. B", "faculty_id": "F2", "max_periods_per_day": 4, "max_periods_per_week": 10}
    ]
    subjects = [
        {"id": 1, "code": "CS101", "name": "DSA", "department_id": 1, "hours_per_week": 2, "is_lab": False, "consecutive_periods": 1, "required_room_type": "Classroom", "is_open_elective": False, "is_interdisciplinary": False, "is_multidisciplinary": False},
        {"id": 2, "code": "CS102", "name": "DBMS", "department_id": 1, "hours_per_week": 2, "is_lab": False, "consecutive_periods": 1, "required_room_type": "Classroom", "is_open_elective": False, "is_interdisciplinary": False, "is_multidisciplinary": False}
    ]
    rooms = [{"id": 1, "room_number": "R101", "room_type": "Classroom", "capacity": 40, "is_active": True}]
    course_offerings = [
        {"id": 1, "subject_id": 1, "class_id": 1, "faculty_id": 1, "room_id": 1, "is_shared": False},
        {"id": 2, "subject_id": 2, "class_id": 1, "faculty_id": 2, "room_id": 1, "is_shared": False}
    ]
    course_enrollments = [
        {"id": 1, "offering_id": 1, "class_id": 1, "student_group_id": None, "enrolled_count": 30},
        {"id": 2, "offering_id": 2, "class_id": 1, "student_group_id": None, "enrolled_count": 30}
    ]
    
    current_entries = [
        {"department_id": 1, "class_id": 1, "subject_id": 1, "faculty_id": 1, "room_id": 1, "day": "Monday", "period": 1, "is_locked": False, "is_ai_generated": True},
        {"department_id": 1, "class_id": 1, "subject_id": 1, "faculty_id": 1, "room_id": 1, "day": "Monday", "period": 2, "is_locked": False, "is_ai_generated": True},
        {"department_id": 1, "class_id": 1, "subject_id": 2, "faculty_id": 2, "room_id": 1, "day": "Tuesday", "period": 1, "is_locked": False, "is_ai_generated": True},
        {"department_id": 1, "class_id": 1, "subject_id": 2, "faculty_id": 2, "room_id": 1, "day": "Tuesday", "period": 2, "is_locked": True, "is_ai_generated": False}
    ]

    all_academic_data = {
        "working_days": working_days,
        "periods_per_day": periods_per_day,
        "departments": departments,
        "classes": classes,
        "faculty": faculty,
        "subjects": subjects,
        "rooms": rooms,
        "course_offerings": course_offerings,
        "course_enrollments": course_enrollments,
        "faculty_availabilities": [{"faculty_id": 1, "day": "Monday", "period": 1, "is_available": False}],
        "room_availabilities": [],
        "fixed_periods": [{"id": 1, "department_id": 1, "class_id": 1, "day": "Tuesday", "period": 2, "activity_type": "Fixed", "is_locked": True}]
    }

    # Faculty 1 becomes unavailable on Monday Period 1
    success, new_entries, stats = TimetablePartialRegenerator.regenerate_minimal_churn(
        current_entries=current_entries,
        affected_faculty_id=1,
        unavailable_day="Monday",
        unavailable_period=1,
        all_academic_data=all_academic_data
    )

    assert success is True
    assert stats["affected_periods_count"] == 1
    assert stats["locked_periods_preserved"] >= 1

    # Verify Faculty 1 is no longer at Monday Period 1
    for e in new_entries:
        if e.get("faculty_id") == 1:
            assert not (e["day"] == "Monday" and e["period"] == 1)
