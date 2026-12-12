from app.routes.auth import router as auth_router
from app.routes.departments import router as departments_router
from app.routes.classes import router as classes_router
from app.routes.faculty import router as faculty_router
from app.routes.subjects import router as subjects_router
from app.routes.rooms import router as rooms_router
from app.routes.availability import router as availability_router
from app.routes.fixed_periods import router as fixed_periods_router
from app.routes.enrollments import router as enrollments_router
from app.routes.timetable import router as timetable_router
from app.routes.exports import router as exports_router
from app.routes.dashboard import router as dashboard_router
from app.routes.students import router as students_router
from app.routes.faculty_leaves import router as faculty_leaves_router
from app.routes.email_settings import router as email_settings_router
from app.routes.chatbot import router as chatbot_router

__all__ = [
    "auth_router",
    "departments_router",
    "classes_router",
    "faculty_router",
    "subjects_router",
    "rooms_router",
    "availability_router",
    "fixed_periods_router",
    "enrollments_router",
    "timetable_router",
    "exports_router",
    "dashboard_router",
    "students_router",
    "faculty_leaves_router",
    "email_settings_router",
    "chatbot_router",
]
