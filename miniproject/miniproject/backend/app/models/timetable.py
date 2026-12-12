from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.session import Base

class TimeSlot(Base):
    __tablename__ = "time_slots"

    id = Column(Integer, primary_key=True, index=True)
    day = Column(String(20), nullable=False)  # Monday, Tuesday, Wednesday, Thursday, Friday, Saturday
    day_index = Column(Integer, nullable=False)  # 0 to 5
    period = Column(Integer, nullable=False)  # 1 to 8
    start_time = Column(String(20), nullable=False)  # e.g., "09:00"
    end_time = Column(String(20), nullable=False)  # e.g., "09:50"
    is_break = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class TimetableVersion(Base):
    """
    Stores historical and current versions of generated timetables.
    Allows version comparison, rollbacks, and audit trails.
    """
    __tablename__ = "timetable_versions"

    id = Column(Integer, primary_key=True, index=True)
    version_number = Column(Integer, nullable=False)
    title = Column(String(200), nullable=False)  # e.g., "Version 1 (Initial Generation)", "Version 2 (Faculty Availability Adjusted)"
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)  # Currently active master timetable
    is_approved = Column(Boolean, default=False)
    is_published = Column(Boolean, default=False)
    approved_at = Column(DateTime, nullable=True)
    published_at = Column(DateTime, nullable=True)
    approved_by = Column(String(100), nullable=True)
    published_by = Column(String(100), nullable=True)
    hard_conflicts_count = Column(Integer, default=0)
    soft_fitness_score = Column(Float, default=100.0)
    total_slots_scheduled = Column(Integer, default=0)
    fixed_periods_count = Column(Integer, default=0)
    created_by = Column(String(100), default="System")
    created_at = Column(DateTime, default=datetime.utcnow)

    entries = relationship("TimetableEntry", back_populates="version", cascade="all, delete-orphan")
    generation_run = relationship("GenerationRun", back_populates="version", uselist=False)

class TimetableEntry(Base):
    """
    Individual period assignment in the timetable.
    """
    __tablename__ = "timetable_entries"

    id = Column(Integer, primary_key=True, index=True)
    version_id = Column(Integer, ForeignKey("timetable_versions.id", ondelete="CASCADE"), nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id", ondelete="CASCADE"), nullable=False)
    class_id = Column(Integer, ForeignKey("classes.id", ondelete="CASCADE"), nullable=False)
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    faculty_id = Column(Integer, ForeignKey("faculty.id", ondelete="SET NULL"), nullable=True)
    room_id = Column(Integer, ForeignKey("rooms.id", ondelete="SET NULL"), nullable=True)
    student_group_id = Column(Integer, ForeignKey("student_groups.id", ondelete="SET NULL"), nullable=True)
    
    day = Column(String(20), nullable=False)  # Monday, Tuesday, ...
    period = Column(Integer, nullable=False)  # 1 to 8
    
    # Flags and metadata
    is_locked = Column(Boolean, default=False)  # 🔒 Fixed period
    is_ai_generated = Column(Boolean, default=True)  # 🤖 AI period
    activity_type = Column(String(50), default="Lecture")  # "Lecture", "Laboratory", "Elective", "Counselling", "Library", "Sports", etc.
    notes = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    version = relationship("TimetableVersion", back_populates="entries")
    department = relationship("Department")
    class_section = relationship("ClassSection")
    subject = relationship("Subject")
    faculty = relationship("Faculty")
    room = relationship("Room")
    student_group = relationship("StudentGroup")

class GenerationRun(Base):
    """
    Logs generation runs, execution metrics, CP-SAT solver status and steps.
    """
    __tablename__ = "generation_runs"

    id = Column(Integer, primary_key=True, index=True)
    version_id = Column(Integer, ForeignKey("timetable_versions.id", ondelete="SET NULL"), nullable=True)
    run_type = Column(String(50), default="full")  # "full", "partial_regeneration"
    status = Column(String(50), default="COMPLETED")  # "PENDING", "OPTIMAL", "FEASIBLE", "INFEASIBLE", "FAILED"
    solver_time_seconds = Column(Float, default=0.0)
    hard_conflicts = Column(Integer, default=0)
    soft_score = Column(Float, default=0.0)
    fixed_periods_preserved_pct = Column(Float, default=100.0)
    steps_log = Column(Text, nullable=True)  # JSON-encoded array of 9 generation steps
    metrics_json = Column(Text, nullable=True)  # Detailed stats JSON
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    version = relationship("TimetableVersion", back_populates="generation_run")

class ConflictLog(Base):
    """
    Deterministic conflict logs detected by the validation and conflict checking engine.
    """
    __tablename__ = "conflicts"

    id = Column(Integer, primary_key=True, index=True)
    version_id = Column(Integer, ForeignKey("timetable_versions.id", ondelete="CASCADE"), nullable=True)
    conflict_type = Column(String(100), nullable=False)  
    # "FACULTY_DOUBLE_BOOKING", "ROOM_DOUBLE_BOOKING", "STUDENT_GROUP_DOUBLE_BOOKING",
    # "FACULTY_UNAVAILABLE", "ROOM_CAPACITY_EXCEEDED", "LAB_ROOM_MISMATCH",
    # "NEP_ELECTIVE_CLASH", "FIXED_PERIOD_VIOLATION", "WEEKLY_HOURS_DEFICIT"
    
    severity = Column(String(20), default="HARD")  # HARD, SOFT, WARNING
    day = Column(String(20), nullable=True)
    period = Column(Integer, nullable=True)
    class_id = Column(Integer, ForeignKey("classes.id", ondelete="SET NULL"), nullable=True)
    faculty_id = Column(Integer, ForeignKey("faculty.id", ondelete="SET NULL"), nullable=True)
    room_id = Column(Integer, ForeignKey("rooms.id", ondelete="SET NULL"), nullable=True)
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="SET NULL"), nullable=True)
    description = Column(Text, nullable=False)
    resolved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
