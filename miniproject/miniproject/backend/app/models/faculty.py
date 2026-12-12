from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.session import Base

class Faculty(Base):
    __tablename__ = "faculty"

    id = Column(Integer, primary_key=True, index=True)
    faculty_id = Column(String(50), unique=True, index=True, nullable=False)  # e.g., "FAC-CSE-001"
    name = Column(String(150), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id", ondelete="CASCADE"), nullable=False)
    designation = Column(String(100), default="Assistant Professor")  # Professor, Associate Professor, Assistant Professor, Guest Lecturer
    max_periods_per_day = Column(Integer, default=4)
    max_periods_per_week = Column(Integer, default=18)
    preferred_periods = Column(Text, nullable=True)  # JSON/comma-separated: e.g. "1,2,3"
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    department = relationship("Department", back_populates="faculty")
    assigned_subjects = relationship("FacultySubject", back_populates="faculty", cascade="all, delete-orphan")
    availabilities = relationship("FacultyAvailability", back_populates="faculty", cascade="all, delete-orphan")

class FacultySubject(Base):
    __tablename__ = "faculty_subjects"

    id = Column(Integer, primary_key=True, index=True)
    faculty_id = Column(Integer, ForeignKey("faculty.id", ondelete="CASCADE"), nullable=False)
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    is_primary = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    faculty = relationship("Faculty", back_populates="assigned_subjects")
    subject = relationship("Subject", back_populates="assigned_faculty")

class FacultyAvailability(Base):
    __tablename__ = "faculty_availability"

    id = Column(Integer, primary_key=True, index=True)
    faculty_id = Column(Integer, ForeignKey("faculty.id", ondelete="CASCADE"), nullable=False)
    day = Column(String(20), nullable=False)  # Monday, Tuesday, Wednesday, Thursday, Friday, Saturday
    period = Column(Integer, nullable=False)  # 1 to 8
    is_available = Column(Boolean, default=True)  # True = Available, False = Unavailable
    is_preferred = Column(Boolean, default=False)  # Soft preference
    reason = Column(String(255), nullable=True)  # e.g., "Research work", "Department meeting"
    created_at = Column(DateTime, default=datetime.utcnow)

    faculty = relationship("Faculty", back_populates="availabilities")

class FacultyLeave(Base):
    __tablename__ = "faculty_leaves"

    id = Column(Integer, primary_key=True, index=True)
    faculty_id = Column(Integer, ForeignKey("faculty.id", ondelete="CASCADE"), nullable=False)
    leave_date = Column(String(50), nullable=False)  # e.g., "2026-09-28"
    day = Column(String(20), nullable=False)  # e.g., "Monday"
    is_full_day = Column(Boolean, default=False)
    start_time = Column(String(20), nullable=True)  # e.g., "10:00 AM"
    end_time = Column(String(20), nullable=True)  # e.g., "01:00 PM"
    period_start = Column(Integer, default=1)
    period_end = Column(Integer, default=8)
    periods_affected = Column(String(100), nullable=True)  # e.g., "2,3"
    reason = Column(String(255), nullable=True)
    status = Column(String(50), default="PENDING")  # PENDING, APPROVED_REPLACEMENT, MANUAL_ASSIGNED, REGENERATED, REJECTED
    suggested_replacement_faculty_id = Column(Integer, ForeignKey("faculty.id", ondelete="SET NULL"), nullable=True)
    suggested_replacement_name = Column(String(150), nullable=True)
    ai_explanation = Column(Text, nullable=True)
    affected_entries_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    resolved_by = Column(String(100), nullable=True)

    faculty = relationship("Faculty", foreign_keys=[faculty_id])
    replacement_faculty = relationship("Faculty", foreign_keys=[suggested_replacement_faculty_id])
