from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class TimetableEntryBase(BaseModel):
    department_id: int
    class_id: int
    subject_id: int
    faculty_id: Optional[int] = None
    room_id: Optional[int] = None
    student_group_id: Optional[int] = None
    day: str
    period: int
    is_locked: bool = False
    is_ai_generated: bool = True
    activity_type: str = "Lecture"
    notes: Optional[str] = None

class TimetableEntryOut(TimetableEntryBase):
    id: int
    version_id: int
    department_name: Optional[str] = None
    department_code: Optional[str] = None
    class_name: Optional[str] = None
    subject_code: Optional[str] = None
    subject_name: Optional[str] = None
    subject_type: Optional[str] = None
    is_lab: Optional[bool] = False
    is_open_elective: Optional[bool] = False
    faculty_name: Optional[str] = None
    room_number: Optional[str] = None
    room_type: Optional[str] = None
    group_name: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class ConflictLogOut(BaseModel):
    id: Optional[int] = None
    version_id: Optional[int] = None
    conflict_type: str
    severity: str
    day: Optional[str] = None
    period: Optional[int] = None
    class_name: Optional[str] = None
    faculty_name: Optional[str] = None
    room_number: Optional[str] = None
    subject_name: Optional[str] = None
    description: str
    resolved: bool = False
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class GenerationStepLog(BaseModel):
    step_number: int
    step_name: str
    status: str  # PENDING, IN_PROGRESS, COMPLETED, FAILED
    details: str
    duration_ms: Optional[float] = 0.0

class GenerationRunOut(BaseModel):
    id: int
    version_id: Optional[int] = None
    run_type: str
    status: str
    solver_time_seconds: float
    hard_conflicts: int
    soft_score: float
    fixed_periods_preserved_pct: float
    steps_log: Optional[str] = None
    metrics_json: Optional[str] = None
    error_message: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class TimetableVersionOut(BaseModel):
    id: int
    version_number: int
    title: str
    description: Optional[str] = None
    is_active: bool
    is_approved: Optional[bool] = False
    is_published: Optional[bool] = False
    approved_at: Optional[datetime] = None
    published_at: Optional[datetime] = None
    approved_by: Optional[str] = None
    published_by: Optional[str] = None
    hard_conflicts_count: int
    soft_fitness_score: float
    total_slots_scheduled: int
    fixed_periods_count: int
    created_by: str
    created_at: Optional[datetime] = None
    generation_run: Optional[GenerationRunOut] = None

    class Config:
        from_attributes = True

class TimetableEntryUpdate(BaseModel):
    faculty_id: Optional[int] = None
    room_id: Optional[int] = None
    subject_id: Optional[int] = None
    day: Optional[str] = None
    period: Optional[int] = None
    notes: Optional[str] = None

class TimetableEntrySwap(BaseModel):
    entry_id_1: int
    entry_id_2: int

class GenerationRequest(BaseModel):
    title: Optional[str] = None
    department_ids: Optional[List[int]] = None
    semester: Optional[int] = 5
    max_solver_time_seconds: Optional[int] = 30
    soft_weights: Optional[Dict[str, float]] = {
        "faculty_preferred_periods": 10.0,
        "minimize_faculty_gaps": 5.0,
        "minimize_student_gaps": 8.0,
        "subject_distribution": 6.0,
        "room_utilization": 4.0
    }

class PartialRegenerationRequest(BaseModel):
    affected_faculty_id: Optional[int] = None
    affected_room_id: Optional[int] = None
    affected_class_id: Optional[int] = None
    unavailable_day: Optional[str] = None
    unavailable_period: Optional[int] = None
    reason: Optional[str] = "Faculty/Room availability updated"
    preserve_unaffected: bool = True

class GenerationResult(BaseModel):
    success: bool
    version_id: Optional[int] = None
    version_number: Optional[int] = None
    status: str
    message: str
    hard_conflicts_count: int
    soft_score: float
    fixed_periods_preserved_pct: float
    solver_time_seconds: float
    steps: List[GenerationStepLog]
    conflicts: List[ConflictLogOut] = []
    stats: Dict[str, Any] = {}
