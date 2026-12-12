from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database.session import get_db
from app.models.subject import Subject, CourseOffering, CourseEnrollment
from app.models.academic import ClassSection
from app.models.faculty import Faculty
from app.models.room import Room
from app.schemas.subject import CourseOfferingCreate, CourseOfferingOut, CourseEnrollmentOut
from app.services.auth_service import require_admin

router = APIRouter(prefix="/enrollments", tags=["NEP 2020 Multidisciplinary Enrollments"])

@router.get("/offerings", response_model=List[CourseOfferingOut])
def get_course_offerings(db: Session = Depends(get_db)):
    offerings = db.query(CourseOffering).all()
    results = []
    for off in offerings:
        enrs = [
            CourseEnrollmentOut(
                id=e.id,
                offering_id=e.offering_id,
                class_id=e.class_id,
                student_group_id=e.student_group_id,
                enrolled_count=e.enrolled_count,
                class_name=e.class_section.name if e.class_section else None,
                group_name=e.student_group.name if e.student_group else None,
                created_at=e.created_at
            ) for e in off.enrollments
        ]
        out = CourseOfferingOut(
            id=off.id,
            subject_id=off.subject_id,
            class_id=off.class_id,
            faculty_id=off.faculty_id,
            room_id=off.room_id,
            semester=off.semester,
            academic_year=off.academic_year,
            is_shared=off.is_shared,
            subject_code=off.subject.code if off.subject else None,
            subject_name=off.subject.name if off.subject else None,
            class_name=off.class_section.name if off.class_section else "Multidisciplinary Cohort",
            faculty_name=off.faculty.name if off.faculty else None,
            room_number=off.room.room_number if off.room else None,
            enrollments=enrs,
            created_at=off.created_at
        )
        results.append(out)
    return results

@router.post("/offerings", response_model=CourseOfferingOut)
def create_course_offering(
    off_in: CourseOfferingCreate,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    offering = CourseOffering(
        subject_id=off_in.subject_id,
        class_id=off_in.class_id,
        faculty_id=off_in.faculty_id,
        room_id=off_in.room_id,
        semester=off_in.semester,
        academic_year=off_in.academic_year,
        is_shared=off_in.is_shared
    )
    db.add(offering)
    db.commit()
    db.refresh(offering)

    for enr in off_in.enrolled_classes:
        db.add(CourseEnrollment(
            offering_id=offering.id,
            class_id=enr.class_id,
            student_group_id=enr.student_group_id,
            enrolled_count=enr.enrolled_count
        ))
    db.commit()
    return offering
