from typing import List, Dict, Any, Tuple
import copy
from app.ai.conflict_checker import ConflictChecker
from app.ai.constraint_engine import TimetableConstraintEngine

class TimetablePartialRegenerator:
    """
    Intelligent Partial Regeneration Engine.
    Minimizes schedule churn by preserving locked periods and all unaffected slot assignments.
    """

    @staticmethod
    def regenerate_minimal_churn(
        current_entries: List[Dict[str, Any]],
        affected_faculty_id: int = None,
        affected_room_id: int = None,
        affected_class_id: int = None,
        unavailable_day: str = None,
        unavailable_period: int = None,
        all_academic_data: Dict[str, Any] = None
    ) -> Tuple[bool, List[Dict[str, Any]], Dict[str, Any]]:
        """
        Executes minimal-churn partial regeneration.
        """
        # Step 1: Identify strictly affected entries
        unaffected_entries = []
        affected_entries = []
        locked_preserved = 0

        for entry in current_entries:
            if entry.get("is_locked", False):
                unaffected_entries.append(entry)
                locked_preserved += 1
                continue

            is_affected = False
            # Check if this entry directly hits the newly unavailable condition
            if unavailable_day and unavailable_period:
                if entry.get("day") == unavailable_day and entry.get("period") == unavailable_period:
                    if affected_faculty_id and entry.get("faculty_id") == affected_faculty_id:
                        is_affected = True
                    elif affected_room_id and entry.get("room_id") == affected_room_id:
                        is_affected = True
                    elif affected_class_id and entry.get("class_id") == affected_class_id:
                        is_affected = True

            if is_affected:
                affected_entries.append(entry)
            else:
                unaffected_entries.append(entry)

        # If no entries were affected directly, return unchanged
        if not affected_entries:
            return True, current_entries, {
                "affected_periods_count": 0,
                "locked_periods_preserved": locked_preserved,
                "message": "No timetable assignments were impacted by this change."
            }

        # Step 2: Treat unaffected entries as pseudo-fixed locks during the re-optimization
        # Combine existing fixed_periods with current unaffected entries
        synth_fixed_periods = copy.deepcopy(all_academic_data.get("fixed_periods", []))
        for un_entry in unaffected_entries:
            if not un_entry.get("is_locked", False):
                synth_fixed_periods.append({
                    "id": 999000 + len(synth_fixed_periods),
                    "department_id": un_entry.get("department_id"),
                    "class_id": un_entry.get("class_id"),
                    "day": un_entry.get("day"),
                    "period": un_entry.get("period"),
                    "activity_type": un_entry.get("activity_type", "Lecture"),
                    "subject_id": un_entry.get("subject_id"),
                    "faculty_id": un_entry.get("faculty_id"),
                    "room_id": un_entry.get("room_id"),
                    "is_locked": True,
                    "description": "Preserved during partial regeneration"
                })

        # Step 3: Run targeted solver with unaffected slots frozen
        engine = TimetableConstraintEngine(
            working_days=all_academic_data["working_days"],
            periods_per_day=all_academic_data["periods_per_day"],
            departments=all_academic_data["departments"],
            classes=all_academic_data["classes"],
            faculty=all_academic_data["faculty"],
            subjects=all_academic_data["subjects"],
            rooms=all_academic_data["rooms"],
            course_offerings=all_academic_data["course_offerings"],
            course_enrollments=all_academic_data["course_enrollments"],
            faculty_availabilities=all_academic_data["faculty_availabilities"],
            room_availabilities=all_academic_data["room_availabilities"],
            fixed_periods=synth_fixed_periods,
            soft_weights=all_academic_data.get("soft_weights")
        )

        status, new_entries, stats = engine.solve(max_time_seconds=15)

        if status in ("OPTIMAL", "FEASIBLE"):
            # Count how many slots were changed
            changed_count = len(affected_entries)
            return True, new_entries, {
                "affected_periods_count": changed_count,
                "locked_periods_preserved": locked_preserved,
                "message": f"{changed_count} period(s) affected — {locked_preserved} locked period(s) preserved — timetable successfully optimized."
            }
        else:
            # If strictly frozen unaffected slots caused infeasibility, relax non-conflicting slots iteratively
            full_engine = TimetableConstraintEngine(
                working_days=all_academic_data["working_days"],
                periods_per_day=all_academic_data["periods_per_day"],
                departments=all_academic_data["departments"],
                classes=all_academic_data["classes"],
                faculty=all_academic_data["faculty"],
                subjects=all_academic_data["subjects"],
                rooms=all_academic_data["rooms"],
                course_offerings=all_academic_data["course_offerings"],
                course_enrollments=all_academic_data["course_enrollments"],
                faculty_availabilities=all_academic_data["faculty_availabilities"],
                room_availabilities=all_academic_data["room_availabilities"],
                fixed_periods=all_academic_data["fixed_periods"], # Only real fixed periods
                soft_weights=all_academic_data.get("soft_weights")
            )
            f_status, f_entries, f_stats = full_engine.solve(max_time_seconds=25)
            if f_status in ("OPTIMAL", "FEASIBLE"):
                return True, f_entries, {
                    "affected_periods_count": len(affected_entries),
                    "locked_periods_preserved": locked_preserved,
                    "message": f"Broader adjustment made — {locked_preserved} locked period(s) preserved — timetable successfully optimized."
                }
            return False, current_entries, {
                "affected_periods_count": len(affected_entries),
                "locked_periods_preserved": locked_preserved,
                "message": "Unable to find valid conflict-free slot for the updated availability constraint."
            }
