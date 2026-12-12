import os
import sys

# Ensure backend directory is in sys.path so 'app' package is always resolvable
_backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database.session import engine, SessionLocal, Base
from app.routes import (
    auth_router,
    departments_router,
    classes_router,
    faculty_router,
    subjects_router,
    rooms_router,
    availability_router,
    fixed_periods_router,
    enrollments_router,
    timetable_router,
    exports_router,
    dashboard_router,
    students_router,
    faculty_leaves_router,
    email_settings_router,
    chatbot_router,
)
from app.services.seed_service import seed_database
# Import models to register tables
import app.models
from sqlalchemy import text, inspect

def ensure_schema_migrations(conn_engine):
    """Safely adds missing columns to existing SQLite database tables."""
    try:
        insp = inspect(conn_engine)
        table_names = insp.get_table_names()
        with conn_engine.connect() as conn:
            if "users" in table_names:
                user_cols = [c["name"] for c in insp.get_columns("users")]
                if "student_id" not in user_cols:
                    conn.execute(text("ALTER TABLE users ADD COLUMN student_id INTEGER"))
                    conn.commit()

            if "timetable_versions" in table_names:
                ver_cols = [c["name"] for c in insp.get_columns("timetable_versions")]
                if "is_approved" not in ver_cols:
                    conn.execute(text("ALTER TABLE timetable_versions ADD COLUMN is_approved BOOLEAN DEFAULT 0"))
                if "is_published" not in ver_cols:
                    conn.execute(text("ALTER TABLE timetable_versions ADD COLUMN is_published BOOLEAN DEFAULT 0"))
                if "approved_at" not in ver_cols:
                    conn.execute(text("ALTER TABLE timetable_versions ADD COLUMN approved_at TIMESTAMP"))
                if "published_at" not in ver_cols:
                    conn.execute(text("ALTER TABLE timetable_versions ADD COLUMN published_at TIMESTAMP"))
                if "approved_by" not in ver_cols:
                    conn.execute(text("ALTER TABLE timetable_versions ADD COLUMN approved_by VARCHAR(100)"))
                if "published_by" not in ver_cols:
                    conn.execute(text("ALTER TABLE timetable_versions ADD COLUMN published_by VARCHAR(100)"))
                conn.commit()
    except Exception as e:
        print(f"[!] Migration check note: {e}")

# Run schema migrations and create new tables
ensure_schema_migrations(engine)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="AI-Based Timetable Generation System Aligned with NEP 2020 for Multidisciplinary Education Structures (SIH25091)",
    version=settings.VERSION,
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_origin_regex=r"^https?://.*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Routers
app.include_router(auth_router, prefix=settings.API_V1_STR)
app.include_router(departments_router, prefix=settings.API_V1_STR)
app.include_router(classes_router, prefix=settings.API_V1_STR)
app.include_router(faculty_router, prefix=settings.API_V1_STR)
app.include_router(subjects_router, prefix=settings.API_V1_STR)
app.include_router(rooms_router, prefix=settings.API_V1_STR)
app.include_router(availability_router, prefix=settings.API_V1_STR)
app.include_router(fixed_periods_router, prefix=settings.API_V1_STR)
app.include_router(enrollments_router, prefix=settings.API_V1_STR)
app.include_router(timetable_router, prefix=settings.API_V1_STR)
app.include_router(exports_router, prefix=settings.API_V1_STR)
app.include_router(dashboard_router, prefix=settings.API_V1_STR)
app.include_router(students_router, prefix=settings.API_V1_STR)
app.include_router(faculty_leaves_router, prefix=settings.API_V1_STR)
app.include_router(email_settings_router, prefix=settings.API_V1_STR)
app.include_router(chatbot_router, prefix=settings.API_V1_STR)

@app.on_event("startup")
def startup_event():
    ensure_schema_migrations(engine)
    db = SessionLocal()
    try:
        seed_result = seed_database(db)
        print(f"[*] Startup Seeding: {seed_result}")
    finally:
        db.close()

@app.get("/")
def root():
    return {
        "system": settings.PROJECT_NAME,
        "project_id": settings.PROJECT_ID,
        "status": "ONLINE",
        "api_docs": f"{settings.API_V1_STR}/docs",
        "nep_2020_compliant": True,
        "optimization_engine": "Google OR-Tools CP-SAT (Constraint Satisfaction)"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}
