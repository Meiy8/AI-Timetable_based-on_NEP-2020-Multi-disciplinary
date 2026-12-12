from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.session import Base

class Subject(Base):
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, index=True, nullable=False)  # e.g., "CS501", "OE-DS301"
    name = Column(String(200), nullable=False)  # e.g., "Artificial Intelligence", "Introduction to Data Science"
    department_id = Column(Integer, ForeignKey("departments.id", ondelete="CASCADE"), nullable=False)
    
    # Subject categories under NEP 2020
    subject_type = Column(String(50), default="Core")  
    # Values: "Core", "Department Elective", "Open Elective", "Multidisciplinary", 
    # "Interdisciplinary", "Skill Enhancement (SEC)", "Ability Enhancement (AEC)", "Value Added (VAC)"
    
    credits = Column(Integer, default=3)
    hours_per_week = Column(Integer, default=3)  # Total period requirement
    is_lab = Column(Boolean, default=False)
    consecutive_periods = Column(Integer, default=1)  # 2 or 3 for lab sessions
    required_room_type = Column(String(50), default="Classroom")  # "Classroom", "Computer Lab", "Electronics Lab", "Mechanical Lab", "Seminar Hall", "Auditorium"
    requires_batch_split = Column(Boolean, default=False)  # True if divided into Batch 1 & Batch 2 for lab
    
    # NEP 2020 flags
    is_open_elective = Column(Boolean, default=False)
    is_interdisciplinary = Column(Boolean, default=False)
    is_multidisciplinary = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    department = relationship("Department", back_populates="subjects")
    assigned_faculty = relationship("FacultySubject", back_populates="subject", cascade="all, delete-orphan")
    offerings = relationship("CourseOffering", back_populates="subject", cascade="all, delete-orphan")

class CourseOffering(Base):
    """
    Represents an offering of a subject to a specific class (or shared across classes in Open Electives)
    """
    __tablename__ = "course_offerings"

    id = Column(Integer, primary_key=True, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    class_id = Column(Integer, ForeignKey("classes.id", ondelete="CASCADE"), nullable=True) # None if shared open elective across multiple classes
    faculty_id = Column(Integer, ForeignKey("faculty.id", ondelete="SET NULL"), nullable=True)
    room_id = Column(Integer, ForeignKey("rooms.id", ondelete="SET NULL"), nullable=True)
    semester = Column(Integer, default=5)
    academic_year = Column(String(50), default="2026-2027")
    is_shared = Column(Boolean, default=False) # NEP 2020 shared elective course
    created_at = Column(DateTime, default=datetime.utcnow)

    subject = relationship("Subject", back_populates="offerings")
    class_section = relationship("ClassSection")
    faculty = relationship("Faculty")
    room = relationship("Room")
    enrollments = relationship("CourseEnrollment", back_populates="offering", cascade="all, delete-orphan")

class CourseEnrollment(Base):
    """
    Represents multidisciplinary/cohort enrollment mapping:
    Which class/batch is enrolled in this course offering and how many students
    """
    __tablename__ = "course_enrollments"

    id = Column(Integer, primary_key=True, index=True)
    offering_id = Column(Integer, ForeignKey("course_offerings.id", ondelete="CASCADE"), nullable=False)
    class_id = Column(Integer, ForeignKey("classes.id", ondelete="CASCADE"), nullable=False)
    student_group_id = Column(Integer, ForeignKey("student_groups.id", ondelete="SET NULL"), nullable=True)
    enrolled_count = Column(Integer, default=30)
    created_at = Column(DateTime, default=datetime.utcnow)

    offering = relationship("CourseOffering", back_populates="enrollments")
    class_section = relationship("ClassSection")
    student_group = relationship("StudentGroup")
