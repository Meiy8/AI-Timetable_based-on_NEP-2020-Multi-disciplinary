from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.session import Base

class Institution(Base):
    __tablename__ = "institutions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    academic_year = Column(String(50), default="2026-2027")
    semester_type = Column(String(50), default="Odd")  # Odd / Even
    working_days = Column(Integer, default=6)  # 5 or 6
    periods_per_day = Column(Integer, default=8)
    slot_duration_minutes = Column(Integer, default=50)
    start_time = Column(String(20), default="09:00")
    end_time = Column(String(20), default="17:00")
    lunch_period = Column(Integer, default=4)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    head_of_department = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    programs = relationship("Program", back_populates="department", cascade="all, delete-orphan")
    classes = relationship("ClassSection", back_populates="department", cascade="all, delete-orphan")
    faculty = relationship("Faculty", back_populates="department", cascade="all, delete-orphan")
    subjects = relationship("Subject", back_populates="department", cascade="all, delete-orphan")

class Program(Base):
    __tablename__ = "programs"

    id = Column(Integer, primary_key=True, index=True)
    department_id = Column(Integer, ForeignKey("departments.id", ondelete="CASCADE"), nullable=False)
    code = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(200), nullable=False)
    degree_level = Column(String(50), default="Undergraduate")  # Undergraduate, Postgraduate, Ph.D.
    duration_years = Column(Integer, default=4)
    created_at = Column(DateTime, default=datetime.utcnow)

    department = relationship("Department", back_populates="programs")
    classes = relationship("ClassSection", back_populates="program", cascade="all, delete-orphan")

class ClassSection(Base):
    __tablename__ = "classes"

    id = Column(Integer, primary_key=True, index=True)
    department_id = Column(Integer, ForeignKey("departments.id", ondelete="CASCADE"), nullable=False)
    program_id = Column(Integer, ForeignKey("programs.id", ondelete="CASCADE"), nullable=True)
    name = Column(String(50), nullable=False)  # e.g., "CSE-A", "ECE-B"
    year = Column(Integer, default=3)  # 1, 2, 3, 4
    semester = Column(Integer, default=5)  # 1 through 8
    section = Column(String(10), default="A")  # A, B, C
    student_strength = Column(Integer, default=60)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    department = relationship("Department", back_populates="classes")
    program = relationship("Program", back_populates="classes")
    student_groups = relationship("StudentGroup", back_populates="class_section", cascade="all, delete-orphan")
    fixed_periods = relationship("FixedPeriod", back_populates="class_section", cascade="all, delete-orphan")

class StudentGroup(Base):
    __tablename__ = "student_groups"

    id = Column(Integer, primary_key=True, index=True)
    class_id = Column(Integer, ForeignKey("classes.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(50), nullable=False)  # e.g., "Batch 1", "Batch 2", "All"
    group_type = Column(String(50), default="batch")  # batch, entire_class, elective_group
    student_count = Column(Integer, default=30)
    created_at = Column(DateTime, default=datetime.utcnow)

    class_section = relationship("ClassSection", back_populates="student_groups")
