from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.session import Base

class FixedPeriod(Base):
    """
    Dedicated Fixed / Locked Periods table.
    The AI constraint optimization engine must load fixed periods FIRST and reserve these slots.
    Fixed periods must NEVER be moved, replaced, or overwritten by the AI timetable generator.
    """
    __tablename__ = "fixed_periods"

    id = Column(Integer, primary_key=True, index=True)
    department_id = Column(Integer, ForeignKey("departments.id", ondelete="CASCADE"), nullable=True) # If None, applies globally
    class_id = Column(Integer, ForeignKey("classes.id", ondelete="CASCADE"), nullable=True) # If None, applies to all classes
    day = Column(String(20), nullable=False) # Monday, Tuesday, Wednesday, Thursday, Friday, Saturday
    period = Column(Integer, nullable=False) # 1 to 8
    
    activity_type = Column(String(50), nullable=False) 
    # e.g., "Laboratory", "Counselling", "Library", "Sports", "Seminar", "Placement Training", "Club Activity", "Lunch Break", "Institutional Activity", "Custom"
    
    subject_id = Column(Integer, ForeignKey("subjects.id", ondelete="SET NULL"), nullable=True)
    faculty_id = Column(Integer, ForeignKey("faculty.id", ondelete="SET NULL"), nullable=True)
    room_id = Column(Integer, ForeignKey("rooms.id", ondelete="SET NULL"), nullable=True)
    student_group_id = Column(Integer, ForeignKey("student_groups.id", ondelete="SET NULL"), nullable=True)
    
    description = Column(Text, nullable=True)
    is_locked = Column(Boolean, default=True, nullable=False) # 🔒 Lock flag
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    department = relationship("Department")
    class_section = relationship("ClassSection", back_populates="fixed_periods")
    subject = relationship("Subject")
    faculty = relationship("Faculty")
    room = relationship("Room", back_populates="fixed_periods")
    student_group = relationship("StudentGroup")
