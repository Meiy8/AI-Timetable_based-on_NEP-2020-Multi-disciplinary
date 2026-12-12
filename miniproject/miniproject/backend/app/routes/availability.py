from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database.session import get_db
from app.models.faculty import Faculty, FacultyAvailability
from app.models.room import Room, RoomAvailability
from app.schemas.faculty import FacultyAvailabilityOut, BatchAvailabilityUpdate
from app.schemas.room import RoomAvailabilityOut, BatchRoomAvailabilityUpdate
from app.services.auth_service import require_faculty_or_admin, get_current_user

router = APIRouter(prefix="/availability", tags=["Availability Management"])

@router.get("/faculty/{faculty_id}", response_model=List[FacultyAvailabilityOut])
def get_faculty_availability(faculty_id: int, db: Session = Depends(get_db)):
    return db.query(FacultyAvailability).filter(FacultyAvailability.faculty_id == faculty_id).all()

@router.post("/faculty/batch")
def update_faculty_availability_batch(
    payload: BatchAvailabilityUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_faculty_or_admin)
):
    # Update or insert
    for item in payload.availabilities:
        fa = db.query(FacultyAvailability).filter(
            FacultyAvailability.faculty_id == payload.faculty_id,
            FacultyAvailability.day == item.day,
            FacultyAvailability.period == item.period
        ).first()
        if fa:
            fa.is_available = item.is_available
            fa.is_preferred = item.is_preferred
            fa.reason = item.reason
        else:
            fa = FacultyAvailability(
                faculty_id=payload.faculty_id,
                day=item.day,
                period=item.period,
                is_available=item.is_available,
                is_preferred=item.is_preferred,
                reason=item.reason
            )
            db.add(fa)
    db.commit()
    return {"message": "Faculty availability updated successfully", "count": len(payload.availabilities)}

@router.get("/room/{room_id}", response_model=List[RoomAvailabilityOut])
def get_room_availability(room_id: int, db: Session = Depends(get_db)):
    return db.query(RoomAvailability).filter(RoomAvailability.room_id == room_id).all()

@router.post("/room/batch")
def update_room_availability_batch(
    payload: BatchRoomAvailabilityUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(require_faculty_or_admin)
):
    for item in payload.availabilities:
        ra = db.query(RoomAvailability).filter(
            RoomAvailability.room_id == payload.room_id,
            RoomAvailability.day == item.day,
            RoomAvailability.period == item.period
        ).first()
        if ra:
            ra.is_available = item.is_available
            ra.reason = item.reason
        else:
            ra = RoomAvailability(
                room_id=payload.room_id,
                day=item.day,
                period=item.period,
                is_available=item.is_available,
                reason=item.reason
            )
            db.add(ra)
    db.commit()
    return {"message": "Room availability updated successfully", "count": len(payload.availabilities)}
