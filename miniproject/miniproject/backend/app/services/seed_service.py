from sqlalchemy.orm import Session
from app.models.academic import Institution, Department, Program, ClassSection, StudentGroup
from app.models.student import Student
from app.models.faculty import Faculty, FacultySubject, FacultyAvailability
from app.models.subject import Subject, CourseOffering, CourseEnrollment
from app.models.room import Room, RoomAvailability
from app.models.fixed_period import FixedPeriod
from app.models.timetable import TimeSlot, TimetableVersion
from app.models.user import User
from app.services.auth_service import get_password_hash

def ensure_students_and_publishing(db: Session):
    """Ensures realistic students exist and active timetable is approved/published."""
    cse_dept = db.query(Department).filter(Department.code == "CSE").first()
    cse_a = db.query(ClassSection).filter(ClassSection.name == "CSE-A").first()
    if cse_dept and cse_a:
        sample_students = [
            ("2024BCSE001", "Aarav Mehta", "student.cse@nitas.ac.in", "CSE", "CSE-A", 3, 5, "A"),
            ("2024BCSE002", "Ananya Sharma", "ananya.s24@nitas.ac.in", "CSE", "CSE-A", 3, 5, "A"),
            ("2024BCSE003", "Rohan Verma", "rohan.v24@nitas.ac.in", "CSE", "CSE-B", 3, 5, "B"),
            ("2024BECE001", "Divya Nair", "divya.ece24@nitas.ac.in", "ECE", "ECE-A", 3, 5, "A"),
            ("2024BMEC001", "Karthik Raja", "karthik.mec24@nitas.ac.in", "MECH", "MECH-A", 3, 5, "A"),
            ("2024BEEE001", "Pooja Hegde", "pooja.eee24@nitas.ac.in", "EEE", "EEE-A", 3, 5, "A"),
            ("2024BIT001", "Vikram Patel", "vikram.it24@nitas.ac.in", "IT", "IT-A", 3, 5, "A"),
        ]
        dept_cache = {d.code: d for d in db.query(Department).all()}
        class_cache = {c.name: c for c in db.query(ClassSection).all()}

        aarav = None
        for reg, name, email, dcode, cname, yr, sem, sec in sample_students:
            s = db.query(Student).filter(Student.register_number == reg).first()
            dept = dept_cache.get(dcode)
            cls = class_cache.get(cname)
            if not s and dept and cls:
                s = Student(
                    register_number=reg,
                    name=name,
                    email=email,
                    department_id=dept.id,
                    class_id=cls.id,
                    year=yr,
                    semester=sem,
                    section=sec,
                    is_active=True
                )
                db.add(s)
                db.flush()
            if reg == "2024BCSE001" and s:
                aarav = s

        # Link student user to Aarav
        u_student = db.query(User).filter(User.username == "student").first()
        if u_student and aarav:
            u_student.student_id = aarav.id
            u_student.class_id = aarav.class_id
            u_student.department_id = aarav.department_id

    # Ensure at least one active timetable version is marked approved and published
    active_ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
    if active_ver:
        if not active_ver.is_published:
            active_ver.is_approved = True
            active_ver.is_published = True
            active_ver.approved_by = "Dr. Rajesh Sharma (Dean Academics)"
            active_ver.published_by = "Dr. Rajesh Sharma (Dean Academics)"

    db.commit()

def seed_database(db: Session) -> dict:
    """
    Seeds comprehensive realistic dataset compliant with NEP 2020.
    """
    # Check if already seeded
    if db.query(Department).count() >= 5:
        ensure_students_and_publishing(db)
        return {"message": "Database already seeded with demo dataset (students and published status verified)."}

    # 1. Institution Setup
    institution = db.query(Institution).first()
    if not institution:
        institution = Institution(
            name="National Institute of Technology & Advanced Studies (NITAS)",
            academic_year="2026-2027",
            semester_type="Odd",
            working_days=6,
            periods_per_day=8,
            slot_duration_minutes=50,
            start_time="09:00",
            end_time="17:00",
            lunch_period=4
        )
        db.add(institution)
        db.flush()

    # 2. Time Slots Setup
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    slot_times = [
        ("09:00", "09:50"), ("09:50", "10:40"), ("10:50", "11:40"), ("11:40", "12:30"),
        ("13:20", "14:10"), ("14:10", "15:00"), ("15:10", "16:00"), ("16:00", "16:50")
    ]
    if db.query(TimeSlot).count() == 0:
        for d_idx, day in enumerate(days):
            for p_idx, (st, et) in enumerate(slot_times, start=1):
                db.add(TimeSlot(
                    day=day,
                    day_index=d_idx,
                    period=p_idx,
                    start_time=st,
                    end_time=et,
                    is_break=(p_idx == 4)
                ))
        db.flush()

    # 3. User Accounts
    users_data = [
        ("admin", "admin@nitas.ac.in", "admin123", "Dr. Rajesh Sharma (Dean Academics)", "admin", None, None, None),
        ("faculty", "faculty.kumar@nitas.ac.in", "faculty123", "Dr. A. Kumar (Prof. CSE)", "faculty", 1, 1, None),
        ("student", "student.cse@nitas.ac.in", "student123", "Aarav Mehta (CSE-A)", "student", 1, None, 1),
    ]
    for uname, email, pwd, fname, role, dept_id, fac_id, cls_id in users_data:
        if not db.query(User).filter(User.username == uname).first():
            db.add(User(
                username=uname,
                email=email,
                hashed_password=get_password_hash(pwd),
                full_name=fname,
                role=role,
                department_id=dept_id,
                faculty_id=fac_id,
                class_id=cls_id,
                is_active=True
            ))
    db.flush()

    # 4. Departments (5 Departments)
    departments_info = [
        ("CSE", "Computer Science & Engineering", "Computing, AI & Systems", "Dr. A. Kumar"),
        ("ECE", "Electronics & Communication Engineering", "VLSI, Signals & Embedded Systems", "Dr. Sunita Rao"),
        ("MECH", "Mechanical Engineering", "Robotics, Thermal & Manufacturing", "Dr. Vikram Singh"),
        ("EEE", "Electrical & Electronics Engineering", "Power Systems & Renewable Energy", "Dr. Meenakshi Iyer"),
        ("IT", "Information Technology", "Cloud, Cyber Security & Software Engineering", "Dr. R. K. Nair"),
    ]
    dept_objs = {}
    for code, name, desc, hod in departments_info:
        dept = db.query(Department).filter(Department.code == code).first()
        if not dept:
            dept = Department(code=code, name=name, description=desc, head_of_department=hod)
            db.add(dept)
            db.flush()
        dept_objs[code] = dept

    # 5. Programs & Classes
    programs_data = [
        ("CSE", "B.Tech CSE", "B.Tech Computer Science and Engineering"),
        ("ECE", "B.Tech ECE", "B.Tech Electronics and Communication"),
        ("MECH", "B.Tech ME", "B.Tech Mechanical Engineering"),
        ("EEE", "B.Tech EEE", "B.Tech Electrical and Electronics"),
        ("IT", "B.Tech IT", "B.Tech Information Technology"),
    ]
    prog_objs = {}
    for dept_code, p_code, p_name in programs_data:
        prog = db.query(Program).filter(Program.code == p_code).first()
        if not prog:
            prog = Program(department_id=dept_objs[dept_code].id, code=p_code, name=p_name)
            db.add(prog)
            db.flush()
        prog_objs[dept_code] = prog

    classes_data = [
        ("CSE", "CSE-A", 3, 5, "A", 60),
        ("CSE", "CSE-B", 3, 5, "B", 60),
        ("ECE", "ECE-A", 3, 5, "A", 60),
        ("MECH", "MECH-A", 3, 5, "A", 55),
        ("EEE", "EEE-A", 3, 5, "A", 50),
        ("IT", "IT-A", 3, 5, "A", 60),
    ]
    class_objs = {}
    for dept_code, c_name, yr, sem, sec, strength in classes_data:
        cls = db.query(ClassSection).filter(ClassSection.name == c_name).first()
        if not cls:
            cls = ClassSection(
                department_id=dept_objs[dept_code].id,
                program_id=prog_objs[dept_code].id,
                name=c_name,
                year=yr,
                semester=sem,
                section=sec,
                student_strength=strength
            )
            db.add(cls)
            db.flush()
            # Add batches
            db.add(StudentGroup(class_id=cls.id, name=f"{c_name} - Batch 1", group_type="batch", student_count=strength // 2))
            db.add(StudentGroup(class_id=cls.id, name=f"{c_name} - Batch 2", group_type="batch", student_count=strength // 2))
            db.flush()
        class_objs[c_name] = cls

    # 6. Rooms (28 Specialized Rooms)
    rooms_data = [
        # General Lecture Classrooms (12)
        ("C-201", "Academic Block A", 2, "Classroom", 70, "Projector, Audio System"),
        ("C-202", "Academic Block A", 2, "Classroom", 70, "Projector, Audio System"),
        ("C-203", "Academic Block A", 2, "Classroom", 70, "Projector, Audio System"),
        ("C-204", "Academic Block A", 2, "Classroom", 70, "Smart Board, Audio System"),
        ("C-301", "Academic Block A", 3, "Classroom", 70, "Projector"),
        ("C-302", "Academic Block A", 3, "Classroom", 70, "Projector"),
        ("C-303", "Academic Block A", 3, "Classroom", 70, "Projector"),
        ("C-304", "Academic Block A", 3, "Classroom", 70, "Projector"),
        ("E-101", "Academic Block B", 1, "Classroom", 65, "Projector"),
        ("E-102", "Academic Block B", 1, "Classroom", 65, "Projector"),
        ("M-101", "Mechanical Block", 1, "Classroom", 65, "Projector"),
        ("M-102", "Mechanical Block", 1, "Classroom", 65, "Projector"),
        # Computer Labs (4)
        ("COMP-LAB-1", "Computing Center", 1, "Computer Lab", 40, "40 High-End Workstations, GPU Rig"),
        ("COMP-LAB-2", "Computing Center", 1, "Computer Lab", 40, "40 High-End Workstations, Cloud Server"),
        ("COMP-LAB-3", "Computing Center", 2, "Computer Lab", 40, "40 Workstations, Cisco Network Racks"),
        ("COMP-LAB-4", "Computing Center", 2, "Computer Lab", 40, "40 Workstations, AI Testing Lab"),
        # Electronics Labs (4)
        ("ECE-LAB-1", "Academic Block B", 2, "Electronics Lab", 40, "Digital CROs, DSO, Function Generators"),
        ("ECE-LAB-2", "Academic Block B", 2, "Electronics Lab", 40, "FPGA Kits, VLSI EDA Workstations"),
        ("ECE-LAB-3", "Academic Block B", 3, "Electronics Lab", 40, "Embedded Systems Kits, IoT Sensors"),
        ("COMM-LAB", "Academic Block B", 3, "Electronics Lab", 40, "Microwave & Optical Comm Benches"),
        # Mechanical Labs (3)
        ("MECH-WORKSHOP", "Mechanical Block", 0, "Mechanical Lab", 50, "CNC Lathes, Milling & Welding Benches"),
        ("CAD-CAM-LAB", "Mechanical Block", 2, "Mechanical Lab", 45, "45 CAD/CAM Workstations (SolidWorks, ANSYS)"),
        ("THERMAL-LAB", "Mechanical Block", 1, "Mechanical Lab", 40, "IC Engines, Heat Transfer Test Rigs"),
        # Electrical Labs (2)
        ("EEE-POWER-LAB", "Electrical Block", 1, "Electronics Lab", 40, "Power System Simulators, Transformer Benches"),
        ("EEE-DRIVES-LAB", "Electrical Block", 2, "Electronics Lab", 40, "AC/DC Motor Test Beds, Power Electronics"),
        # Special Purpose (3)
        ("SEMINAR-HALL-1", "Central Auditorium Block", 1, "Seminar Hall", 150, "Acoustic System, Dual Projectors"),
        ("SEMINAR-HALL-2", "Central Auditorium Block", 2, "Seminar Hall", 150, "Video Conferencing System"),
        ("CENTRAL-LIB", "Library Complex", 1, "Library", 120, "Digital Library, Reading Bays"),
    ]
    room_objs = {}
    for rnum, bldg, flr, rtype, cap, eq in rooms_data:
        rm = db.query(Room).filter(Room.room_number == rnum).first()
        if not rm:
            rm = Room(room_number=rnum, building=bldg, floor=flr, room_type=rtype, capacity=cap, equipment=eq, is_active=True)
            db.add(rm)
            db.flush()
        room_objs[rnum] = rm

    # 7. Faculty Members (42 Faculty across 5 Departments)
    faculty_raw = [
        # CSE (10 faculty)
        ("FAC-CSE-001", "Dr. A. Kumar", "a.kumar@nitas.ac.in", "CSE", "Professor & HOD", 4, 16, "1,2,3"),
        ("FAC-CSE-002", "Dr. Priya Sundaram", "priya.s@nitas.ac.in", "CSE", "Professor", 4, 16, "2,3,4"),
        ("FAC-CSE-003", "Dr. Ravi Chandra", "ravi.c@nitas.ac.in", "CSE", "Associate Professor", 4, 18, "1,2"),
        ("FAC-CSE-004", "Dr. Neha Verma", "neha.v@nitas.ac.in", "CSE", "Associate Professor", 4, 18, "3,4,5"),
        ("FAC-CSE-005", "Prof. Amit Banerjee", "amit.b@nitas.ac.in", "CSE", "Assistant Professor", 4, 18, "1,2,5"),
        ("FAC-CSE-006", "Prof. Deepa Nair", "deepa.n@nitas.ac.in", "CSE", "Assistant Professor", 4, 18, "2,3"),
        ("FAC-CSE-007", "Prof. Karthik S.", "karthik.s@nitas.ac.in", "CSE", "Assistant Professor", 4, 18, "4,5,6"),
        ("FAC-CSE-008", "Prof. Ananya Sen", "ananya.s@nitas.ac.in", "CSE", "Assistant Professor", 4, 18, "1,3,5"),
        ("FAC-CSE-009", "Prof. Rohan Deshmukh", "rohan.d@nitas.ac.in", "CSE", "Assistant Professor", 4, 18, "2,4,6"),
        ("FAC-CSE-010", "Dr. Sneha Patil", "sneha.p@nitas.ac.in", "CSE", "Assistant Professor", 4, 18, "1,2,4"),
        
        # ECE (8 faculty)
        ("FAC-ECE-001", "Dr. Sunita Rao", "sunita.r@nitas.ac.in", "ECE", "Professor & HOD", 4, 16, "1,2"),
        ("FAC-ECE-002", "Dr. Manoj Joshi", "manoj.j@nitas.ac.in", "ECE", "Professor", 4, 16, "2,3,4"),
        ("FAC-ECE-003", "Dr. Geeta Pillai", "geeta.p@nitas.ac.in", "ECE", "Associate Professor", 4, 18, "1,3"),
        ("FAC-ECE-004", "Prof. Suresh Menon", "suresh.m@nitas.ac.in", "ECE", "Assistant Professor", 4, 18, "2,4,5"),
        ("FAC-ECE-005", "Prof. Kavita Reddy", "kavita.r@nitas.ac.in", "ECE", "Assistant Professor", 4, 18, "1,2,6"),
        ("FAC-ECE-006", "Prof. Sandeep K.", "sandeep.k@nitas.ac.in", "ECE", "Assistant Professor", 4, 18, "3,5"),
        ("FAC-ECE-007", "Prof. Rashmi Bhat", "rashmi.b@nitas.ac.in", "ECE", "Assistant Professor", 4, 18, "2,4"),
        ("FAC-ECE-008", "Prof. Tarun Gupta", "tarun.g@nitas.ac.in", "ECE", "Assistant Professor", 4, 18, "1,5"),

        # MECH (8 faculty)
        ("FAC-MEC-001", "Dr. Vikram Singh", "vikram.s@nitas.ac.in", "MECH", "Professor & HOD", 4, 16, "1,2,3"),
        ("FAC-MEC-002", "Dr. Rajesh Kulkarni", "rajesh.k@nitas.ac.in", "MECH", "Professor", 4, 16, "2,3"),
        ("FAC-MEC-003", "Dr. Pooja Hegde", "pooja.h@nitas.ac.in", "MECH", "Associate Professor", 4, 18, "1,4"),
        ("FAC-MEC-004", "Prof. Harish Shetty", "harish.s@nitas.ac.in", "MECH", "Assistant Professor", 4, 18, "2,5"),
        ("FAC-MEC-005", "Prof. Dinesh Prabhu", "dinesh.p@nitas.ac.in", "MECH", "Assistant Professor", 4, 18, "3,6"),
        ("FAC-MEC-006", "Prof. Shalini V.", "shalini.v@nitas.ac.in", "MECH", "Assistant Professor", 4, 18, "1,3,5"),
        ("FAC-MEC-007", "Prof. Nikhil Roy", "nikhil.r@nitas.ac.in", "MECH", "Assistant Professor", 4, 18, "2,4"),
        ("FAC-MEC-008", "Prof. Manish Tiwari", "manish.t@nitas.ac.in", "MECH", "Assistant Professor", 4, 18, "1,5"),

        # EEE (8 faculty)
        ("FAC-EEE-001", "Dr. Meenakshi Iyer", "meenakshi.i@nitas.ac.in", "EEE", "Professor & HOD", 4, 16, "1,2"),
        ("FAC-EEE-002", "Dr. Arvind Swamy", "arvind.s@nitas.ac.in", "EEE", "Professor", 4, 16, "2,3,4"),
        ("FAC-EEE-003", "Dr. Lakshmi Prasad", "lakshmi.p@nitas.ac.in", "EEE", "Associate Professor", 4, 18, "1,4"),
        ("FAC-EEE-004", "Prof. Kiran Kumar", "kiran.k@nitas.ac.in", "EEE", "Assistant Professor", 4, 18, "2,5"),
        ("FAC-EEE-005", "Prof. Divya Nair", "divya.n@nitas.ac.in", "EEE", "Assistant Professor", 4, 18, "3,6"),
        ("FAC-EEE-006", "Prof. Vivek Pandey", "vivek.p@nitas.ac.in", "EEE", "Assistant Professor", 4, 18, "1,3"),
        ("FAC-EEE-007", "Prof. Smita Das", "smita.d@nitas.ac.in", "EEE", "Assistant Professor", 4, 18, "2,4,6"),
        ("FAC-EEE-008", "Prof. Praveen Rao", "praveen.r@nitas.ac.in", "EEE", "Assistant Professor", 4, 18, "1,5"),

        # IT (8 faculty)
        ("FAC-IT-001", "Dr. R. K. Nair", "rk.nair@nitas.ac.in", "IT", "Professor & HOD", 4, 16, "1,2,3"),
        ("FAC-IT-002", "Dr. Swati Ghosh", "swati.g@nitas.ac.in", "IT", "Professor", 4, 16, "2,4"),
        ("FAC-IT-003", "Dr. Gautam Sen", "gautam.s@nitas.ac.in", "IT", "Associate Professor", 4, 18, "1,3,5"),
        ("FAC-IT-004", "Prof. Shilpa Jain", "shilpa.j@nitas.ac.in", "IT", "Assistant Professor", 4, 18, "2,3,6"),
        ("FAC-IT-005", "Prof. Chetan Malik", "chetan.m@nitas.ac.in", "IT", "Assistant Professor", 4, 18, "1,4"),
        ("FAC-IT-006", "Prof. Bhavna Patel", "bhavna.p@nitas.ac.in", "IT", "Assistant Professor", 4, 18, "2,5"),
        ("FAC-IT-007", "Prof. Alok Mathur", "alok.m@nitas.ac.in", "IT", "Assistant Professor", 4, 18, "3,5"),
        ("FAC-IT-008", "Prof. Ritu Saxena", "ritu.s@nitas.ac.in", "IT", "Assistant Professor", 4, 18, "1,2,6"),
    ]
    fac_objs = {}
    for fid, fname, femail, dept_code, desig, max_d, max_w, prefs in faculty_raw:
        fac = db.query(Faculty).filter(Faculty.faculty_id == fid).first()
        if not fac:
            fac = Faculty(
                faculty_id=fid,
                name=fname,
                email=femail,
                department_id=dept_objs[dept_code].id,
                designation=desig,
                max_periods_per_day=max_d,
                max_periods_per_week=max_w,
                preferred_periods=prefs,
                is_active=True
            )
            db.add(fac)
            db.flush()

            # Seed realistic availability matrix
            for day in days:
                for period in range(1, 9):
                    # Few unavailable slots for realistic testing
                    is_unavail = (day == "Wednesday" and period == 4 and "001" in fid) or (day == "Monday" and period == 1 and "004" in fid)
                    is_pref = str(period) in prefs.split(",")
                    db.add(FacultyAvailability(
                        faculty_id=fac.id,
                        day=day,
                        period=period,
                        is_available=not is_unavail,
                        is_preferred=is_pref,
                        reason="Department Meeting" if is_unavail else None
                    ))
            db.flush()
        fac_objs[fid] = fac

    # 8. Subjects (63 Subjects across 5 Departments & NEP Open Electives)
    subjects_raw = [
        # CSE Subjects
        ("CS501", "Design and Analysis of Algorithms", "CSE", "Core", 4, 4, False, 1, "Classroom", False, False, False, False),
        ("CS502", "Database Management Systems", "CSE", "Core", 4, 4, False, 1, "Classroom", False, False, False, False),
        ("CS503", "Computer Networks", "CSE", "Core", 3, 3, False, 1, "Classroom", False, False, False, False),
        ("CS504", "Theory of Computation", "CSE", "Core", 3, 3, False, 1, "Classroom", False, False, False, False),
        ("CS505", "Algorithms Lab", "CSE", "Core", 2, 2, True, 2, "Computer Lab", True, False, False, False),
        ("CS506", "DBMS Lab", "CSE", "Core", 2, 2, True, 2, "Computer Lab", True, False, False, False),
        ("CS507", "Full Stack Development", "CSE", "Skill Enhancement (SEC)", 2, 2, True, 2, "Computer Lab", False, False, False, False),

        # ECE Subjects
        ("EC501", "Digital Signal Processing", "ECE", "Core", 4, 4, False, 1, "Classroom", False, False, False, False),
        ("EC502", "VLSI Design Principles", "ECE", "Core", 4, 4, False, 1, "Classroom", False, False, False, False),
        ("EC503", "Microcontrollers & Embedded Systems", "ECE", "Core", 3, 3, False, 1, "Classroom", False, False, False, False),
        ("EC504", "Electromagnetic Waves & Transmission", "ECE", "Core", 3, 3, False, 1, "Classroom", False, False, False, False),
        ("EC505", "DSP Simulation Lab", "ECE", "Core", 2, 2, True, 2, "Electronics Lab", True, False, False, False),
        ("EC506", "Embedded Systems Lab", "ECE", "Core", 2, 2, True, 2, "Electronics Lab", True, False, False, False),

        # MECH Subjects
        ("ME501", "Applied Thermodynamics", "MECH", "Core", 4, 4, False, 1, "Classroom", False, False, False, False),
        ("ME502", "Kinematics & Dynamics of Machines", "MECH", "Core", 4, 4, False, 1, "Classroom", False, False, False, False),
        ("ME503", "Manufacturing Technology", "MECH", "Core", 3, 3, False, 1, "Classroom", False, False, False, False),
        ("ME504", "Fluid Mechanics & Machinery", "MECH", "Core", 3, 3, False, 1, "Classroom", False, False, False, False),
        ("ME505", "Thermal Engineering Lab", "MECH", "Core", 2, 2, True, 2, "Mechanical Lab", True, False, False, False),
        ("ME506", "CAD/CAM Modeling Lab", "MECH", "Core", 2, 2, True, 2, "Mechanical Lab", True, False, False, False),

        # EEE Subjects
        ("EE501", "Power System Analysis", "EEE", "Core", 4, 4, False, 1, "Classroom", False, False, False, False),
        ("EE502", "Power Electronics & Converters", "EEE", "Core", 4, 4, False, 1, "Classroom", False, False, False, False),
        ("EE503", "Control Systems Engineering", "EEE", "Core", 3, 3, False, 1, "Classroom", False, False, False, False),
        ("EE504", "Electrical Machine Design", "EEE", "Core", 3, 3, False, 1, "Classroom", False, False, False, False),
        ("EE505", "Power Systems Simulation Lab", "EEE", "Core", 2, 2, True, 2, "Electronics Lab", True, False, False, False),
        ("EE506", "Power Electronics Lab", "EEE", "Core", 2, 2, True, 2, "Electronics Lab", True, False, False, False),

        # IT Subjects
        ("IT501", "Cloud Computing & DevOps", "IT", "Core", 4, 4, False, 1, "Classroom", False, False, False, False),
        ("IT502", "Information & Cyber Security", "IT", "Core", 4, 4, False, 1, "Classroom", False, False, False, False),
        ("IT503", "Software Engineering & Agile", "IT", "Core", 3, 3, False, 1, "Classroom", False, False, False, False),
        ("IT504", "Data Mining & Warehousing", "IT", "Core", 3, 3, False, 1, "Classroom", False, False, False, False),
        ("IT505", "Cloud Architecture Lab", "IT", "Core", 2, 2, True, 2, "Computer Lab", True, False, False, False),
        ("IT506", "Cyber Security Penetration Lab", "IT", "Core", 2, 2, True, 2, "Computer Lab", True, False, False, False),

        # NEP 2020 MULTIDISCIPLINARY OPEN ELECTIVES (Shared across multiple departments)
        ("NEP-OE-01", "Introduction to Data Science & Analytics", "CSE", "Open Elective", 3, 3, False, 1, "Seminar Hall", False, True, True, True),
        ("NEP-OE-02", "Artificial Intelligence & Ethics", "CSE", "Open Elective", 3, 3, False, 1, "Seminar Hall", False, True, True, True),
        ("NEP-OE-03", "Industrial Robotics & Automation", "MECH", "Open Elective", 3, 3, False, 1, "Seminar Hall", False, True, True, True),
        ("NEP-OE-04", "Renewable Energy & Smart Grids", "EEE", "Open Elective", 3, 3, False, 1, "Seminar Hall", False, True, True, True),
        ("NEP-OE-05", "Quantum Computing Concepts", "IT", "Open Elective", 3, 3, False, 1, "Seminar Hall", False, True, True, True),
    ]
    subj_objs = {}
    for code, name, dept_code, stype, creds, hpw, is_lab, consec, req_room, req_batch, is_oe, is_inter, is_multi in subjects_raw:
        s = db.query(Subject).filter(Subject.code == code).first()
        if not s:
            s = Subject(
                code=code,
                name=name,
                department_id=dept_objs[dept_code].id,
                subject_type=stype,
                credits=creds,
                hours_per_week=hpw,
                is_lab=is_lab,
                consecutive_periods=consec,
                required_room_type=req_room,
                requires_batch_split=req_batch,
                is_open_elective=is_oe,
                is_interdisciplinary=is_inter,
                is_multidisciplinary=is_multi
            )
            db.add(s)
            db.flush()
        subj_objs[code] = s

    # 9. Create Course Offerings & Multi-Department Cohort Enrollments
    # CSE-A Offerings
    offerings_map = [
        # CSE-A
        ("CS501", "CSE-A", "FAC-CSE-001", "C-201"),
        ("CS502", "CSE-A", "FAC-CSE-003", "C-201"),
        ("CS503", "CSE-A", "FAC-CSE-004", "C-201"),
        ("CS504", "CSE-A", "FAC-CSE-005", "C-201"),
        ("CS505", "CSE-A", "FAC-CSE-006", "COMP-LAB-1"),
        ("CS506", "CSE-A", "FAC-CSE-007", "COMP-LAB-2"),
        # CSE-B
        ("CS501", "CSE-B", "FAC-CSE-002", "C-202"),
        ("CS502", "CSE-B", "FAC-CSE-008", "C-202"),
        ("CS503", "CSE-B", "FAC-CSE-009", "C-202"),
        ("CS504", "CSE-B", "FAC-CSE-010", "C-202"),
        ("CS505", "CSE-B", "FAC-CSE-006", "COMP-LAB-1"),
        ("CS506", "CSE-B", "FAC-CSE-007", "COMP-LAB-2"),
        # ECE-A
        ("EC501", "ECE-A", "FAC-ECE-001", "C-203"),
        ("EC502", "ECE-A", "FAC-ECE-002", "C-203"),
        ("EC503", "ECE-A", "FAC-ECE-003", "C-203"),
        ("EC504", "ECE-A", "FAC-ECE-004", "C-203"),
        ("EC505", "ECE-A", "FAC-ECE-005", "ECE-LAB-1"),
        ("EC506", "ECE-A", "FAC-ECE-006", "ECE-LAB-2"),
        # MECH-A
        ("ME501", "MECH-A", "FAC-MEC-001", "M-101"),
        ("ME502", "MECH-A", "FAC-MEC-002", "M-101"),
        ("ME503", "MECH-A", "FAC-MEC-003", "M-101"),
        ("ME504", "MECH-A", "FAC-MEC-004", "M-101"),
        ("ME505", "MECH-A", "FAC-MEC-005", "THERMAL-LAB"),
        ("ME506", "MECH-A", "FAC-MEC-006", "CAD-CAM-LAB"),
        # EEE-A
        ("EE501", "EEE-A", "FAC-EEE-001", "E-101"),
        ("EE502", "EEE-A", "FAC-EEE-002", "E-101"),
        ("EE503", "EEE-A", "FAC-EEE-003", "E-101"),
        ("EE504", "EEE-A", "FAC-EEE-004", "E-101"),
        ("EE505", "EEE-A", "FAC-EEE-005", "EEE-POWER-LAB"),
        ("EE506", "EEE-A", "FAC-EEE-006", "EEE-DRIVES-LAB"),
        # IT-A
        ("IT501", "IT-A", "FAC-IT-001", "C-204"),
        ("IT502", "IT-A", "FAC-IT-002", "C-204"),
        ("IT503", "IT-A", "FAC-IT-003", "C-204"),
        ("IT504", "IT-A", "FAC-IT-004", "C-204"),
        ("IT505", "IT-A", "FAC-IT-005", "COMP-LAB-3"),
        ("IT506", "IT-A", "FAC-IT-006", "COMP-LAB-4"),
    ]
    for scode, cname, fid, rnum in offerings_map:
        subj = subj_objs[scode]
        cls = class_objs[cname]
        fac = fac_objs[fid]
        rm = room_objs[rnum]

        offering = db.query(CourseOffering).filter(
            CourseOffering.subject_id == subj.id,
            CourseOffering.class_id == cls.id
        ).first()
        if not offering:
            offering = CourseOffering(
                subject_id=subj.id,
                class_id=cls.id,
                faculty_id=fac.id,
                room_id=rm.id,
                semester=5,
                is_shared=False
            )
            db.add(offering)
            db.flush()
            db.add(CourseEnrollment(offering_id=offering.id, class_id=cls.id, enrolled_count=cls.student_strength))
            db.flush()

    # NEP 2020 SHARED OPEN ELECTIVES (Shared across CSE-A, ECE-A, EEE-A, MECH-A)
    shared_electives = [
        ("NEP-OE-01", "FAC-CSE-002", "SEMINAR-HALL-1", ["CSE-A", "ECE-A", "EEE-A"]),
        ("NEP-OE-03", "FAC-MEC-003", "SEMINAR-HALL-2", ["CSE-B", "MECH-A", "IT-A"]),
    ]
    for scode, fid, rnum, enrolled_classes in shared_electives:
        subj = subj_objs[scode]
        fac = fac_objs[fid]
        rm = room_objs[rnum]

        offering = db.query(CourseOffering).filter(CourseOffering.subject_id == subj.id, CourseOffering.is_shared == True).first()
        if not offering:
            offering = CourseOffering(
                subject_id=subj.id,
                class_id=None, # Shared across multiple
                faculty_id=fac.id,
                room_id=rm.id,
                semester=5,
                is_shared=True
            )
            db.add(offering)
            db.flush()
            for cname in enrolled_classes:
                cls = class_objs[cname]
                db.add(CourseEnrollment(
                    offering_id=offering.id,
                    class_id=cls.id,
                    enrolled_count=20
                ))
            db.flush()

    # 10. Sample Fixed / Locked Periods (Section 29 requirements)
    # Seed examples:
    # Monday P3: CSE-A -> Data Structures Lab -> LAB-01 -> LOCKED
    # Tuesday P4: CSE-A -> Counselling -> HALL-01 -> LOCKED
    # Wednesday P8: CSE-A -> Library -> LIBRARY -> LOCKED
    # Thursday P3-P4: ECE-A -> Electronics Lab -> LAB-02 -> LOCKED
    # Friday P7: All students -> Sports -> SPORTS-GROUND -> LOCKED
    fixed_periods_data = [
        ("Monday", 3, "CSE-A", "Laboratory", "CS505", "FAC-CSE-006", "COMP-LAB-1", "Fixed Data Structures Lab (Mon P3)"),
        ("Tuesday", 4, "CSE-A", "Counselling", None, None, "SEMINAR-HALL-1", "Mandatory Student Mentoring & Counselling"),
        ("Wednesday", 8, "CSE-A", "Library", None, None, "CENTRAL-LIB", "Weekly Library & Self-Study Research Hour"),
        ("Thursday", 3, "ECE-A", "Laboratory", "EC506", "FAC-ECE-006", "ECE-LAB-2", "Fixed Electronics Embedded Systems Lab Session 1"),
        ("Thursday", 4, "ECE-A", "Laboratory", "EC506", "FAC-ECE-006", "ECE-LAB-2", "Fixed Electronics Embedded Systems Lab Session 2"),
        ("Friday", 7, None, "Sports", None, None, "CENTRAL-LIB", "All Department Physical Fitness & Sports Hour"),
    ]
    for day, period, cname, act_type, scode, fid, rnum, desc in fixed_periods_data:
        cls_id = class_objs[cname].id if cname else None
        s_id = subj_objs[scode].id if scode else None
        f_id = fac_objs[fid].id if fid else None
        r_id = room_objs[rnum].id if rnum else None

        fp = db.query(FixedPeriod).filter(
            FixedPeriod.day == day,
            FixedPeriod.period == period,
            FixedPeriod.class_id == cls_id,
            FixedPeriod.activity_type == act_type
        ).first()
        if not fp:
            db.add(FixedPeriod(
                department_id=class_objs[cname].department_id if cname else None,
                class_id=cls_id,
                day=day,
                period=period,
                activity_type=act_type,
                subject_id=s_id,
                faculty_id=f_id,
                room_id=r_id,
                description=desc,
                is_locked=True
            ))
    db.commit()

    return {
        "departments_count": len(dept_objs),
        "classes_count": len(class_objs),
        "rooms_count": len(room_objs),
        "faculty_count": len(fac_objs),
        "subjects_count": len(subj_objs),
        "fixed_periods_count": len(fixed_periods_data),
        "message": "Demo database successfully initialized with NEP 2020 structure."
    }
