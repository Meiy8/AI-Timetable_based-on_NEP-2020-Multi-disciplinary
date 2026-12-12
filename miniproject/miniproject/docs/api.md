# REST API Specification — SIH25091 Timetable Engine

## Authentication & Users
- `POST /api/auth/login` — Login with username/password, returns JWT token and user profile
- `GET /api/auth/me` — Retrieve current authenticated user profile
- `POST /api/auth/register` — Register new user (Admin only)
- `POST /api/auth/seed` — Seed or reset demo database with full 5-department dataset

## Timetable Generation & Versioning
- `POST /api/timetable/generate` — Trigger 9-step CP-SAT optimization timetable generation
- `POST /api/timetable/regenerate` — Trigger partial regeneration preserving unaffected slots
- `GET /api/timetable` — Query current active timetable with filtering by department, class, faculty, room, day
- `GET /api/timetable/validate` — Validate active timetable against 15+ hard constraint rules
- `GET /api/timetable/conflicts` — List detected conflict logs with explanations
- `GET /api/timetable/versions` — List historical timetable versions
- `POST /api/timetable/versions/{id}/restore` — Rollback to an earlier valid timetable version

## Fixed / Locked Periods 🔒
- `GET /api/fixed-periods` — List all frozen periods
- `POST /api/fixed-periods` — Create a locked fixed period (Lab, Counselling, Library, Sports, etc.)
- `PUT /api/fixed-periods/{id}` — Update or unlock a fixed period
- `DELETE /api/fixed-periods/{id}` — Remove a fixed period

## Academic Structure
- `GET /api/departments`, `POST /api/departments`
- `GET /api/classes`, `POST /api/classes`
- `GET /api/programs`
- `GET /api/faculty`, `POST /api/faculty`
- `GET /api/subjects`, `POST /api/subjects`
- `GET /api/rooms`, `POST /api/rooms`

## Availability Matrices
- `GET /api/availability/faculty/{id}` — Get faculty weekly availability matrix
- `POST /api/availability/faculty/batch` — Bulk update faculty availability and preferences
- `GET /api/availability/room/{id}` — Get room weekly availability matrix
- `POST /api/availability/room/batch` — Bulk update room availability

## Multidisciplinary Enrollments
- `GET /api/enrollments/offerings` — List all course offerings with cohort enrollments
- `POST /api/enrollments/offerings` — Create shared multidisciplinary course offering

## Document Exports
- `GET /api/timetable/export/pdf` — Download publication-grade PDF timetable
- `GET /api/timetable/export/excel` — Download styled Excel (.xlsx) timetable

## Dashboard Analytics
- `GET /api/dashboard/stats` — Summary metrics, department distribution, room utilization
