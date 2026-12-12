from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.session import Base

class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    room_number = Column(String(50), unique=True, index=True, nullable=False)  # e.g., "C-201", "LAB-01", "SEMINAR-1"
    building = Column(String(100), default="Main Academic Block")
    floor = Column(Integer, default=1)
    room_type = Column(String(50), default="Classroom")  
    # "Classroom", "Computer Lab", "Electronics Lab", "Mechanical Lab", "Seminar Hall", "Auditorium", "Library", "Other"
    
    capacity = Column(Integer, default=60)
    equipment = Column(Text, nullable=True)  # e.g., "Projector, 40 High-End PCs, Smart Board"
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    availabilities = relationship("RoomAvailability", back_populates="room", cascade="all, delete-orphan")
    fixed_periods = relationship("FixedPeriod", back_populates="room", cascade="all, delete-orphan")

class RoomAvailability(Base):
    __tablename__ = "room_availability"

    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("rooms.id", ondelete="CASCADE"), nullable=False)
    day = Column(String(20), nullable=False)
    period = Column(Integer, nullable=False)
    is_available = Column(Boolean, default=True)
    reason = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    room = relationship("Room", back_populates="availabilities")
