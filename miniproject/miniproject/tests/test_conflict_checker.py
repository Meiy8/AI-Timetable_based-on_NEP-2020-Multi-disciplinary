import pytest
from app.ai.conflict_checker import ConflictChecker

def test_conflict_checker_detects_faculty_clash():
    entries = [
        {"class_id": 1, "subject_id": 1, "faculty_id": 10, "room_id": 101, "day": "Monday", "period": 2},
        {"class_id": 2, "subject_id": 2, "faculty_id": 10, "room_id": 102, "day": "Monday", "period": 2}
    ]
    faculty_dict = {10: {"name": "Dr. Clash"}}
    classes_dict = {1: {"name": "CSE-A"}, 2: {"name": "ECE-A"}}
    subjects_dict = {1: {"name": "AI", "is_open_elective": False}, 2: {"name": "VLSI", "is_open_elective": False}}
    rooms_dict = {101: {"room_number": "C-101", "capacity": 50}, 102: {"room_number": "C-102", "capacity": 50}}

    conflicts, summary = ConflictChecker.check_all_conflicts(
        entries=entries,
        fixed_periods=[],
        faculty_availabilities=[],
        room_availabilities=[],
        rooms_dict=rooms_dict,
        classes_dict=classes_dict,
        subjects_dict=subjects_dict,
        faculty_dict=faculty_dict,
        course_offerings_dict={},
        course_enrollments=[]
    )

    assert summary["faculty_conflicts"] == 1
    assert "Dr. Clash is assigned to multiple distinct classes" in conflicts[0]["description"]
