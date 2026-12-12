from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database.session import get_db
from app.models.room import Room, RoomAvailability
from app.schemas.room import RoomCreate, RoomUpdate, RoomOut, RoomAvailabilityOut
from app.services.auth_service import require_admin

router = APIRouter(prefix="/rooms", tags=["Rooms"])

@router.get("", response_model=List[RoomOut])
def get_rooms(db: Session = Depends(get_db)):
    rooms = db.query(Room).all()
    results = []
    for r in rooms:
        out = RoomOut(
            id=r.id,
            room_number=r.room_number,
            building=r.building,
            floor=r.floor,
            room_type=r.room_type,
            capacity=r.capacity,
            equipment=r.equipment,
            is_active=r.is_active,
            availabilities=[
                RoomAvailabilityOut(
                    id=ra.id,
                    room_id=ra.room_id,
                    day=ra.day,
                    period=ra.period,
                    is_available=ra.is_available,
                    reason=ra.reason
                ) for ra in r.availabilities
            ],
            created_at=r.created_at
        )
        results.append(out)
    return results

@router.post("", response_model=RoomOut)
def create_room(room_in: RoomCreate, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    if db.query(Room).filter(Room.room_number == room_in.room_number).first():
        raise HTTPException(status_code=400, detail="Room number already exists")
    r = Room(
        room_number=room_in.room_number.upper(),
        building=room_in.building,
        floor=room_in.floor,
        room_type=room_in.room_type,
        capacity=room_in.capacity,
        equipment=room_in.equipment,
        is_active=room_in.is_active
    )
    db.add(r)
    db.commit()
    db.refresh(r)
    return r

@router.put("/{room_id}", response_model=RoomOut)
def update_room(
    room_id: int,
    room_in: RoomUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    r = db.query(Room).filter(Room.id == room_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Room not found")

    if room_in.building is not None:
        r.building = room_in.building
    if room_in.floor is not None:
        r.floor = room_in.floor
    if room_in.room_type is not None:
        r.room_type = room_in.room_type
    if room_in.capacity is not None:
        r.capacity = room_in.capacity
    if room_in.equipment is not None:
        r.equipment = room_in.equipment
    if room_in.is_active is not None:
        r.is_active = room_in.is_active

    db.commit()
    db.refresh(r)
    return r

@router.delete("/{room_id}")
def delete_room(
    room_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    r = db.query(Room).filter(Room.id == room_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Room not found")

    db.delete(r)
    db.commit()
    return {"message": "Room deleted successfully"}

