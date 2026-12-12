from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class RoomAvailabilityBase(BaseModel):
    day: str
    period: int
    is_available: bool = True
    reason: Optional[str] = None

class RoomAvailabilityCreate(RoomAvailabilityBase):
    room_id: int

class RoomAvailabilityOut(RoomAvailabilityBase):
    id: int
    room_id: int
    class Config:
        from_attributes = True

class RoomBase(BaseModel):
    room_number: str
    building: str = "Main Academic Block"
    floor: int = 1
    room_type: str = "Classroom"
    capacity: int = 60
    equipment: Optional[str] = None
    is_active: bool = True

class RoomCreate(RoomBase):
    pass

class RoomUpdate(BaseModel):
    building: Optional[str] = None
    floor: Optional[int] = None
    room_type: Optional[str] = None
    capacity: Optional[int] = None
    equipment: Optional[str] = None
    is_active: Optional[bool] = None

class RoomOut(RoomBase):
    id: int
    availabilities: List[RoomAvailabilityOut] = []
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True

class BatchRoomAvailabilityUpdate(BaseModel):
    room_id: int
    availabilities: List[RoomAvailabilityBase]
