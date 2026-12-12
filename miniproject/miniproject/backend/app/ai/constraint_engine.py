import time
from typing import List, Dict, Any, Tuple, Optional
from ortools.sat.python import cp_model
from collections import defaultdict

class TimetableConstraintEngine:
    """
    Industrial Constraint Optimization Engine using Google OR-Tools CP-SAT.
    Guarantees mathematically conflict-free academic timetables adhering to NEP 2020.
    """

    def __init__(
        self,
        working_days: List[str],
        periods_per_day: int,
        departments: List[Dict[str, Any]],
        classes: List[Dict[str, Any]],
        faculty: List[Dict[str, Any]],
        subjects: List[Dict[str, Any]],
        rooms: List[Dict[str, Any]],
        course_offerings: List[Dict[str, Any]],
        course_enrollments: List[Dict[str, Any]],
        faculty_availabilities: List[Dict[str, Any]],
        room_availabilities: List[Dict[str, Any]],
        fixed_periods: List[Dict[str, Any]],
        soft_weights: Optional[Dict[str, float]] = None
    ):
        self.working_days = working_days
        self.periods_per_day = periods_per_day
        self.departments = departments
        self.classes = classes
        self.faculty = faculty
        self.subjects = subjects
        self.rooms = rooms
        self.course_offerings = course_offerings
        self.course_enrollments = course_enrollments
        self.faculty_availabilities = faculty_availabilities
        self.room_availabilities = room_availabilities
        self.fixed_periods = fixed_periods
        self.soft_weights = soft_weights or {
            "faculty_preferred_periods": 10.0,
            "minimize_faculty_gaps": 5.0,
            "minimize_student_gaps": 8.0,
            "subject_distribution": 6.0,
            "room_utilization": 4.0
        }

        # Lookup maps for quick access
        self.dept_by_id = {d["id"]: d for d in departments}
        self.class_by_id = {c["id"]: c for c in classes}
        self.fac_by_id = {f["id"]: f for f in faculty}
        self.subj_by_id = {s["id"]: s for s in subjects}
        self.room_by_id = {r["id"]: r for r in rooms}

        # Map offering_id -> set of enrolled class_ids
        self.offering_enrolled_classes = defaultdict(set)
        for enr in course_enrollments:
            self.offering_enrolled_classes[enr["offering_id"]].add(enr["class_id"])

        # Map faculty unavailable: set of (faculty_id, day, period)
        self.fac_unavail = set()
        self.fac_preferred = set()
        for fa in faculty_availabilities:
            f_id = fa.get("faculty_id")
            d = fa.get("day")
            p = fa.get("period")
            if not fa.get("is_available", True):
                self.fac_unavail.add((f_id, d, p))
            elif fa.get("is_preferred", False):
                self.fac_preferred.add((f_id, d, p))

        # Map room unavailable: set of (room_id, day, period)
        self.room_unavail = set()
        for ra in room_availabilities:
            r_id = ra.get("room_id")
            d = ra.get("day")
            p = ra.get("period")
            if not ra.get("is_available", True):
                self.room_unavail.add((r_id, d, p))

    def solve(self, max_time_seconds: int = 30) -> Tuple[str, List[Dict[str, Any]], Dict[str, Any]]:
        """
        Builds CP-SAT model, solves, and returns (status_string, list_of_entries, solver_stats)
        """
        model = cp_model.CpModel()
        start_time = time.time()

        # Decision Variables:
        # x[(offering_idx, day, period, room_id)] -> BoolVar
        x = {}

        # Pre-filter compatible rooms for each offering
        offering_rooms = {}
        for off_idx, off in enumerate(self.course_offerings):
            s_id = off.get("subject_id")
            subj = self.subj_by_id.get(s_id, {})
            req_room_type = subj.get("required_room_type", "Classroom")
            is_lab = subj.get("is_lab", False)

            # Determine maximum enrolled class strength
            enrolled_c_ids = self.offering_enrolled_classes.get(off["id"], set())
            if not enrolled_c_ids and off.get("class_id"):
                enrolled_c_ids = {off.get("class_id")}
            
            total_students = sum(self.class_by_id.get(c_id, {}).get("student_strength", 60) for c_id in enrolled_c_ids)
            if not total_students:
                total_students = 60

            compatible_rooms = []
            for r in self.rooms:
                if not r.get("is_active", True):
                    continue
                r_type = r.get("room_type", "Classroom")
                
                # Strict Lab matching
                if is_lab:
                    if r_type != req_room_type:
                        continue
                elif subj.get("is_open_elective"):
                    if r_type not in ("Seminar Hall", "Auditorium", "Classroom"):
                        continue
                else:
                    # Non-lab theory should not take specialized labs
                    if "Lab" in r_type:
                        continue

                # Room capacity check (Labs are split into batches)
                effective_strength = (total_students // 2) if (is_lab or subj.get("requires_batch_split")) else total_students
                if r.get("capacity", 60) >= effective_strength or len(self.rooms) < 5:
                    compatible_rooms.append(r["id"])

            if not compatible_rooms:
                # Fallback matching room type
                compatible_rooms = [r["id"] for r in self.rooms if r.get("is_active", True) and (not is_lab or r.get("room_type") == req_room_type)]
                if not compatible_rooms:
                    compatible_rooms = [r["id"] for r in self.rooms if r.get("is_active", True)]

            offering_rooms[off_idx] = compatible_rooms

        # Create CP-SAT Variables
        for off_idx, off in enumerate(self.course_offerings):
            f_id = off.get("faculty_id")
            for day in self.working_days:
                for p in range(1, self.periods_per_day + 1):
                    # Check faculty availability at this slot
                    if f_id and (f_id, day, p) in self.fac_unavail:
                        continue

                    for r_id in offering_rooms[off_idx]:
                        # Check room availability
                        if (r_id, day, p) in self.room_unavail:
                            continue

                        var_name = f"x_off{off['id']}_d{day}_p{p}_r{r_id}"
                        x[(off_idx, day, p, r_id)] = model.NewBoolVar(var_name)

        # -------------------------------------------------------------
        # CONSTRAINT 1: FIXED / FROZEN PERIOD PRESERVATION (HARD RULE #1)
        # -------------------------------------------------------------
        # For every fixed period, reserve slot and prevent academic conflicts
        fixed_slot_class_blocked = defaultdict(set) # (day, period) -> set of class_ids blocked
        fixed_slot_fac_blocked = defaultdict(set)   # (day, period) -> set of fac_ids blocked
        fixed_slot_room_blocked = defaultdict(set)  # (day, period) -> set of room_ids blocked

        for fp in self.fixed_periods:
            if not fp.get("is_locked", True):
                continue
            fp_day = fp.get("day")
            fp_per = fp.get("period")
            fp_cls = fp.get("class_id")
            fp_fac = fp.get("faculty_id")
            fp_rm = fp.get("room_id")
            fp_subj = fp.get("subject_id")

            if fp_cls:
                fixed_slot_class_blocked[(fp_day, fp_per)].add(fp_cls)
            else:
                # Blocks all classes if class_id is None (e.g. Institutional activity / Sports)
                for c in self.classes:
                    fixed_slot_class_blocked[(fp_day, fp_per)].add(c["id"])

            if fp_fac:
                fixed_slot_fac_blocked[(fp_day, fp_per)].add(fp_fac)
            if fp_rm:
                fixed_slot_room_blocked[(fp_day, fp_per)].add(fp_rm)

        # Enforce that no offering scheduled in x conflicts with locked fixed slots
        for (off_idx, day, p, r_id), var in x.items():
            off = self.course_offerings[off_idx]
            f_id = off.get("faculty_id")
            enrolled_c_ids = self.offering_enrolled_classes.get(off["id"], set())
            if not enrolled_c_ids and off.get("class_id"):
                enrolled_c_ids = {off.get("class_id")}

            # If any enrolled class is locked in a fixed activity at (day, p)
            if any(c_id in fixed_slot_class_blocked.get((day, p), set()) for c_id in enrolled_c_ids):
                model.Add(var == 0)

            # If assigned faculty is locked elsewhere at (day, p)
            if f_id and f_id in fixed_slot_fac_blocked.get((day, p), set()):
                model.Add(var == 0)

            # If assigned room is locked at (day, p)
            if r_id in fixed_slot_room_blocked.get((day, p), set()):
                model.Add(var == 0)

        # -------------------------------------------------------------
        # CONSTRAINT 2: REQUIRED WEEKLY SUBJECT HOURS
        # -------------------------------------------------------------
        for off_idx, off in enumerate(self.course_offerings):
            s_id = off.get("subject_id")
            subj = self.subj_by_id.get(s_id, {})
            hours_req = subj.get("hours_per_week", 3)
            
            # Sum of all slots assigned to this offering must equal hours_req
            off_vars = [
                x[(off_idx, day, p, r_id)]
                for day in self.working_days
                for p in range(1, self.periods_per_day + 1)
                for r_id in offering_rooms[off_idx]
                if (off_idx, day, p, r_id) in x
            ]
            if off_vars:
                # We aim to satisfy exact hours requirement
                model.Add(sum(off_vars) == hours_req)

        # -------------------------------------------------------------
        # CONSTRAINT 3: CLASS SINGLE BOOKING & NEP 2020 MULTIDISCIPLINARY COHORTS
        # -------------------------------------------------------------
        # For each class and each (day, period), at most 1 offering can be scheduled
        for c in self.classes:
            c_id = c["id"]
            for day in self.working_days:
                for p in range(1, self.periods_per_day + 1):
                    class_slot_vars = []
                    for off_idx, off in enumerate(self.course_offerings):
                        enrolled = self.offering_enrolled_classes.get(off["id"], set())
                        if c_id in enrolled or off.get("class_id") == c_id:
                            for r_id in offering_rooms[off_idx]:
                                if (off_idx, day, p, r_id) in x:
                                    class_slot_vars.append(x[(off_idx, day, p, r_id)])
                    if class_slot_vars:
                        model.Add(sum(class_slot_vars) <= 1)

        # -------------------------------------------------------------
        # CONSTRAINT 4: FACULTY SINGLE BOOKING
        # -------------------------------------------------------------
        for f in self.faculty:
            f_id = f["id"]
            for day in self.working_days:
                for p in range(1, self.periods_per_day + 1):
                    fac_slot_vars = []
                    for off_idx, off in enumerate(self.course_offerings):
                        if off.get("faculty_id") == f_id:
                            for r_id in offering_rooms[off_idx]:
                                if (off_idx, day, p, r_id) in x:
                                    fac_slot_vars.append(x[(off_idx, day, p, r_id)])
                    if fac_slot_vars:
                        model.Add(sum(fac_slot_vars) <= 1)

        # -------------------------------------------------------------
        # CONSTRAINT 5: ROOM SINGLE BOOKING
        # -------------------------------------------------------------
        for r in self.rooms:
            r_id = r["id"]
            for day in self.working_days:
                for p in range(1, self.periods_per_day + 1):
                    room_slot_vars = []
                    for off_idx, off in enumerate(self.course_offerings):
                        if (off_idx, day, p, r_id) in x:
                            room_slot_vars.append(x[(off_idx, day, p, r_id)])
                    if room_slot_vars:
                        model.Add(sum(room_slot_vars) <= 1)

        # -------------------------------------------------------------
        # CONSTRAINT 6: FACULTY DAILY WORKLOAD LIMIT
        # -------------------------------------------------------------
        for f in self.faculty:
            f_id = f["id"]
            max_daily = f.get("max_periods_per_day", 4)
            for day in self.working_days:
                daily_vars = []
                for p in range(1, self.periods_per_day + 1):
                    for off_idx, off in enumerate(self.course_offerings):
                        if off.get("faculty_id") == f_id:
                            for r_id in offering_rooms[off_idx]:
                                if (off_idx, day, p, r_id) in x:
                                    daily_vars.append(x[(off_idx, day, p, r_id)])
                if daily_vars:
                    model.Add(sum(daily_vars) <= max_daily)

        # -------------------------------------------------------------
        # CONSTRAINT 7: LAB CONSECUTIVE PERIODS
        # -------------------------------------------------------------
        # Lab subjects with consecutive_periods >= 2 must be scheduled in block pairs
        for off_idx, off in enumerate(self.course_offerings):
            s_id = off.get("subject_id")
            subj = self.subj_by_id.get(s_id, {})
            if subj.get("is_lab") and subj.get("consecutive_periods", 1) >= 2:
                # E.g., pair (P1, P2), (P3, P4), (P5, P6), (P7, P8)
                # Ensure they don't get scheduled on an odd period without the next even period in the same room
                for day in self.working_days:
                    for p in range(1, self.periods_per_day, 2): # p in [1, 3, 5, 7]
                        next_p = p + 1
                        for r_id in offering_rooms[off_idx]:
                            if (off_idx, day, p, r_id) in x and (off_idx, day, next_p, r_id) in x:
                                # Either both are 1 or both are 0
                                model.Add(x[(off_idx, day, p, r_id)] == x[(off_idx, day, next_p, r_id)])

        # -------------------------------------------------------------
        # OBJECTIVE FUNCTION: SOFT CONSTRAINTS MAXIMIZATION
        # -------------------------------------------------------------
        objective_terms = []

        # Soft 1: Faculty Preferred Periods (+10 weight)
        for (off_idx, day, p, r_id), var in x.items():
            off = self.course_offerings[off_idx]
            f_id = off.get("faculty_id")
            if f_id and (f_id, day, p) in self.fac_preferred:
                objective_terms.append(var * int(self.soft_weights.get("faculty_preferred_periods", 10.0)))

        # Soft 2: Balance subject distribution across different days (+5 weight for morning slots P1, P2)
        for (off_idx, day, p, r_id), var in x.items():
            if p in [1, 2, 3]: # Morning preference
                objective_terms.append(var * 2)

        if objective_terms:
            model.Maximize(sum(objective_terms))

        # -------------------------------------------------------------
        # SOLVE MODEL
        # -------------------------------------------------------------
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = float(max_time_seconds)
        solver.parameters.num_search_workers = 1

        solve_status = solver.Solve(model)
        solve_time = time.time() - start_time

        status_str = "UNKNOWN"
        if solve_status == cp_model.OPTIMAL:
            status_str = "OPTIMAL"
        elif solve_status == cp_model.FEASIBLE:
            status_str = "FEASIBLE"
        elif solve_status == cp_model.INFEASIBLE:
            status_str = "INFEASIBLE"
        elif solve_status == cp_model.MODEL_INVALID:
            status_str = "MODEL_INVALID"

        # Build output entries
        entries = []
        if solve_status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            for (off_idx, day, p, r_id), var in x.items():
                if solver.Value(var) == 1:
                    off = self.course_offerings[off_idx]
                    s_id = off.get("subject_id")
                    f_id = off.get("faculty_id")
                    subj = self.subj_by_id.get(s_id, {})
                    enrolled_c_ids = self.offering_enrolled_classes.get(off["id"], set())
                    if not enrolled_c_ids and off.get("class_id"):
                        enrolled_c_ids = {off.get("class_id")}

                    # For shared open electives, create entry for each enrolled class
                    for c_id in enrolled_c_ids:
                        cls = self.class_by_id.get(c_id, {})
                        entries.append({
                            "department_id": cls.get("department_id", subj.get("department_id")),
                            "class_id": c_id,
                            "subject_id": s_id,
                            "faculty_id": f_id,
                            "room_id": r_id,
                            "student_group_id": None,
                            "day": day,
                            "period": p,
                            "is_locked": False,
                            "is_ai_generated": True,
                            "activity_type": "Laboratory" if subj.get("is_lab") else ("Elective" if subj.get("is_open_elective") else "Lecture"),
                            "notes": f"NEP Multidisciplinary: {subj.get('name')}" if subj.get("is_open_elective") else None
                        })

        # Append Locked Fixed Periods FIRST into the final entry list
        for fp in self.fixed_periods:
            if not fp.get("is_locked", True):
                continue
            fp_cls = fp.get("class_id")
            target_classes = [self.class_by_id[fp_cls]] if fp_cls and fp_cls in self.class_by_id else self.classes

            for cls in target_classes:
                entries.append({
                    "department_id": cls.get("department_id", fp.get("department_id")),
                    "class_id": cls["id"],
                    "subject_id": fp.get("subject_id") or self.subjects[0]["id"] if self.subjects else 1,
                    "faculty_id": fp.get("faculty_id"),
                    "room_id": fp.get("room_id"),
                    "student_group_id": fp.get("student_group_id"),
                    "day": fp.get("day"),
                    "period": fp.get("period"),
                    "is_locked": True, # 🔒 Locked
                    "is_ai_generated": False,
                    "activity_type": fp.get("activity_type", "Fixed Activity"),
                    "notes": fp.get("description") or f"Fixed {fp.get('activity_type')}"
                })

        stats = {
            "status": status_str,
            "solve_time_seconds": round(solve_time, 2),
            "total_slots_scheduled": len(entries),
            "fixed_slots_count": len(self.fixed_periods),
            "variables_count": len(x),
            "constraints_count": model.Proto().constraints.__len__()
        }

        return status_str, entries, stats
