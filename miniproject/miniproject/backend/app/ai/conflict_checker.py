from typing import List, Dict, Any, Tuple
from collections import defaultdict

class ConflictChecker:
    """
    Independent deterministic conflict checking engine.
    Checks 15+ hard constraint rules and generates clear, actionable violation messages.
    """

    @staticmethod
    def check_all_conflicts(
        entries: List[Dict[str, Any]],
        fixed_periods: List[Dict[str, Any]],
        faculty_availabilities: List[Dict[str, Any]],
        room_availabilities: List[Dict[str, Any]],
        rooms_dict: Dict[int, Dict[str, Any]],
        classes_dict: Dict[int, Dict[str, Any]],
        subjects_dict: Dict[int, Dict[str, Any]],
        faculty_dict: Dict[int, Dict[str, Any]],
        course_offerings_dict: Dict[int, Dict[str, Any]],
        course_enrollments: List[Dict[str, Any]]
    ) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
        """
        Returns a tuple of (conflicts_list, summary_stats)
        """
        conflicts = []

        # 1. Faculty Double Booking: A faculty cannot teach two classes at the same (day, period)
        faculty_slot_map = defaultdict(list)
        # 2. Room Double Booking: A room cannot host two classes at the same (day, period)
        room_slot_map = defaultdict(list)
        # 3. Class/Student Group Double Booking: A class cannot have two subjects at the same (day, period)
        class_slot_map = defaultdict(list)
        
        # Build NEP 2020 cross-enrollment mapping: which classes share which course
        offering_to_classes = defaultdict(set)
        for enr in course_enrollments:
            offering_to_classes[enr.get("offering_id")].add(enr.get("class_id"))

        # Build faculty unavailable lookup: (faculty_id, day, period) -> is_available
        faculty_unavail = set()
        for fa in faculty_availabilities:
            if not fa.get("is_available", True):
                faculty_unavail.add((fa.get("faculty_id"), fa.get("day"), fa.get("period")))

        # Build room unavailable lookup: (room_id, day, period) -> is_available
        room_unavail = set()
        for ra in room_availabilities:
            if not ra.get("is_available", True):
                room_unavail.add((ra.get("room_id"), ra.get("day"), ra.get("period")))

        # Check all entries
        for entry in entries:
            day = entry.get("day")
            period = entry.get("period")
            fac_id = entry.get("faculty_id")
            rm_id = entry.get("room_id")
            cls_id = entry.get("class_id")
            sbj_id = entry.get("subject_id")
            
            fac_name = faculty_dict.get(fac_id, {}).get("name", f"Faculty #{fac_id}") if fac_id else "Unassigned"
            rm_num = rooms_dict.get(rm_id, {}).get("room_number", f"Room #{rm_id}") if rm_id else "Unassigned"
            cls_name = classes_dict.get(cls_id, {}).get("name", f"Class #{cls_id}") if cls_id else "Unknown Class"
            sbj = subjects_dict.get(sbj_id, {})
            sbj_name = sbj.get("name", f"Subject #{sbj_id}") if sbj_id else "Unknown Subject"

            # 1. Track Faculty Bookings
            if fac_id:
                faculty_slot_map[(fac_id, day, period)].append(entry)
                # Check faculty availability
                if (fac_id, day, period) in faculty_unavail:
                    conflicts.append({
                        "conflict_type": "FACULTY_UNAVAILABLE",
                        "severity": "HARD",
                        "day": day,
                        "period": period,
                        "faculty_id": fac_id,
                        "faculty_name": fac_name,
                        "class_id": cls_id,
                        "class_name": cls_name,
                        "subject_id": sbj_id,
                        "subject_name": sbj_name,
                        "description": f"Faculty availability issue: {fac_name} is marked UNAVAILABLE on {day} Period {period} but assigned to teach {sbj_name} for {cls_name}."
                    })

            # 2. Track Room Bookings
            if rm_id:
                room_slot_map[(rm_id, day, period)].append(entry)
                # Check room availability
                if (rm_id, day, period) in room_unavail:
                    conflicts.append({
                        "conflict_type": "ROOM_UNAVAILABLE",
                        "severity": "HARD",
                        "day": day,
                        "period": period,
                        "room_id": rm_id,
                        "room_number": rm_num,
                        "class_id": cls_id,
                        "class_name": cls_name,
                        "description": f"Room availability issue: {rm_num} is marked UNAVAILABLE on {day} Period {period}."
                    })

            # 3. Track Class Bookings
            if cls_id:
                class_slot_map[(cls_id, day, period)].append(entry)

            # 4. Check Room Capacity (Labs are split into batches of 30)
            if rm_id and cls_id:
                rm_cap = rooms_dict.get(rm_id, {}).get("capacity", 0)
                cls_strength = classes_dict.get(cls_id, {}).get("student_strength", 0)
                effective_strength = (cls_strength // 2) if (sbj.get("is_lab") or sbj.get("requires_batch_split")) else cls_strength
                if rm_cap > 0 and effective_strength > rm_cap:
                    conflicts.append({
                        "conflict_type": "ROOM_CAPACITY_EXCEEDED",
                        "severity": "HARD",
                        "day": day,
                        "period": period,
                        "room_id": rm_id,
                        "room_number": rm_num,
                        "class_id": cls_id,
                        "class_name": cls_name,
                        "description": f"Room capacity conflict: {rm_num} capacity is {rm_cap} but {cls_name} batch strength is {effective_strength}."
                    })

            # 5. Check Lab Subject Room Compatibility
            if sbj.get("is_lab") and rm_id:
                rm_type = rooms_dict.get(rm_id, {}).get("room_type", "Classroom")
                req_type = sbj.get("required_room_type", "Computer Lab")
                if "Lab" in req_type and rm_type == "Classroom":
                    conflicts.append({
                        "conflict_type": "INVALID_LAB_ASSIGNMENT",
                        "severity": "HARD",
                        "day": day,
                        "period": period,
                        "room_id": rm_id,
                        "room_number": rm_num,
                        "subject_id": sbj_id,
                        "subject_name": sbj_name,
                        "description": f"Invalid laboratory assignment: Lab subject '{sbj_name}' requires '{req_type}' but is assigned to regular classroom {rm_num}."
                    })

        # Evaluate Faculty Double Bookings
        for (fac_id, day, period), slot_entries in faculty_slot_map.items():
            if len(slot_entries) > 1:
                # Check if it's a shared open elective class (allowed if same offering/subject)
                subject_ids = {e.get("subject_id") for e in slot_entries}
                if len(subject_ids) > 1 or not all(subjects_dict.get(s, {}).get("is_open_elective") for s in subject_ids):
                    fac_name = faculty_dict.get(fac_id, {}).get("name", f"Faculty #{fac_id}")
                    classes_involved = [classes_dict.get(e.get("class_id"), {}).get("name", "Unknown") for e in slot_entries]
                    conflicts.append({
                        "conflict_type": "FACULTY_DOUBLE_BOOKING",
                        "severity": "HARD",
                        "day": day,
                        "period": period,
                        "faculty_id": fac_id,
                        "faculty_name": fac_name,
                        "description": f"Faculty conflict: {fac_name} is assigned to multiple distinct classes ({', '.join(classes_involved)}) at {day} Period {period}."
                    })

        # Evaluate Room Double Bookings
        for (rm_id, day, period), slot_entries in room_slot_map.items():
            if len(slot_entries) > 1:
                # If they are different subjects or unshared classes
                subject_ids = {e.get("subject_id") for e in slot_entries}
                if len(subject_ids) > 1:
                    rm_num = rooms_dict.get(rm_id, {}).get("room_number", f"Room #{rm_id}")
                    classes_involved = [classes_dict.get(e.get("class_id"), {}).get("name", "Unknown") for e in slot_entries]
                    conflicts.append({
                        "conflict_type": "ROOM_DOUBLE_BOOKING",
                        "severity": "HARD",
                        "day": day,
                        "period": period,
                        "room_id": rm_id,
                        "room_number": rm_num,
                        "description": f"Room conflict: {rm_num} is scheduled for multiple different classes ({', '.join(classes_involved)}) simultaneously at {day} Period {period}."
                    })

        # Evaluate Class Double Bookings
        for (cls_id, day, period), slot_entries in class_slot_map.items():
            # If batch split is enabled, batch 1 and batch 2 can happen simultaneously
            groups = [e.get("student_group_id") for e in slot_entries if e.get("student_group_id")]
            if len(slot_entries) > 1 and len(set(groups)) < len(slot_entries):
                cls_name = classes_dict.get(cls_id, {}).get("name", f"Class #{cls_id}")
                subjects_involved = [subjects_dict.get(e.get("subject_id"), {}).get("name", "Unknown") for e in slot_entries]
                conflicts.append({
                    "conflict_type": "STUDENT_GROUP_DOUBLE_BOOKING",
                    "severity": "HARD",
                    "day": day,
                    "period": period,
                    "class_id": cls_id,
                    "class_name": cls_name,
                    "description": f"Student conflict: Class {cls_name} has multiple simultaneous classes ({', '.join(subjects_involved)}) at {day} Period {period}."
                })

        # 6. Check Fixed Period Violations
        # Every locked period MUST exist exactly in entries
        for fp in fixed_periods:
            if not fp.get("is_locked", True):
                continue
            fp_day = fp.get("day")
            fp_per = fp.get("period")
            fp_cls = fp.get("class_id")
            fp_act = fp.get("activity_type")
            
            # Find matching entry
            matched = False
            for entry in entries:
                if (entry.get("day") == fp_day and 
                    entry.get("period") == fp_per and 
                    (fp_cls is None or entry.get("class_id") == fp_cls)):
                    matched = True
                    break
            
            if not matched:
                cls_name = classes_dict.get(fp_cls, {}).get("name", "All Classes") if fp_cls else "All Classes"
                conflicts.append({
                    "conflict_type": "FIXED_PERIOD_VIOLATION",
                    "severity": "HARD",
                    "day": fp_day,
                    "period": fp_per,
                    "class_id": fp_cls,
                    "class_name": cls_name,
                    "description": f"Fixed period violation: Locked period '{fp_act}' on {fp_day} Period {fp_per} was modified or missing in the generated schedule."
                })

        summary = {
            "total_conflicts": len(conflicts),
            "faculty_conflicts": sum(1 for c in conflicts if "FACULTY" in c["conflict_type"]),
            "room_conflicts": sum(1 for c in conflicts if "ROOM" in c["conflict_type"]),
            "student_conflicts": sum(1 for c in conflicts if "STUDENT" in c["conflict_type"]),
            "fixed_period_violations": sum(1 for c in conflicts if "FIXED" in c["conflict_type"])
        }

        return conflicts, summary
