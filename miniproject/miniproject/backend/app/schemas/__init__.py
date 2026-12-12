from app.schemas.auth import Token, TokenData, UserLogin, UserCreate, UserOut
from app.schemas.academic import (
    InstitutionBase, InstitutionOut,
    DepartmentBase, DepartmentCreate, DepartmentUpdate, DepartmentOut,
    ProgramBase, ProgramCreate, ProgramOut,
    StudentGroupBase, StudentGroupCreate, StudentGroupOut,
    ClassSectionBase, ClassSectionCreate, ClassSectionUpdate, ClassSectionOut
)
from app.schemas.student import (
    StudentBase, StudentCreate, StudentUpdate, StudentOut
)
from app.schemas.faculty import (
    FacultyBase, FacultyCreate, FacultyUpdate, FacultyOut,
    FacultyAvailabilityBase, FacultyAvailabilityCreate, FacultyAvailabilityOut,
    BatchAvailabilityUpdate, FacultyLeaveCreate, FacultyLeaveOut, ManualAssignRequest
)
from app.schemas.subject import (
    SubjectBase, SubjectCreate, SubjectUpdate, SubjectOut,
    CourseOfferingBase, CourseOfferingCreate, CourseOfferingOut,
    CourseEnrollmentBase, CourseEnrollmentCreate, CourseEnrollmentOut
)
from app.schemas.room import (
    RoomBase, RoomCreate, RoomUpdate, RoomOut,
    RoomAvailabilityBase, RoomAvailabilityCreate, RoomAvailabilityOut,
    BatchRoomAvailabilityUpdate
)
from app.schemas.fixed_period import (
    FixedPeriodBase, FixedPeriodCreate, FixedPeriodUpdate, FixedPeriodOut
)
from app.schemas.timetable import (
    TimetableEntryBase, TimetableEntryOut, TimetableEntryUpdate, TimetableEntrySwap,
    ConflictLogOut, GenerationStepLog, GenerationRunOut,
    TimetableVersionOut, GenerationRequest, PartialRegenerationRequest, GenerationResult
)
