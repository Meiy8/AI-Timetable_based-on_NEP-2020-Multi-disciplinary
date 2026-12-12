# AI-Based Timetable Generation System Aligned with NEP 2020

## Project Information
- **Project ID**: SIH25091
- **Project Title**: AI-Based Timetable Generation System Aligned with NEP 2020 for Multidisciplinary Education Structures
- **Core Technology Stack**:
  - **AI / Optimization Engine**: Google OR-Tools CP-SAT (Constraint Satisfaction Programming)
  - **Backend**: Python 3.12, FastAPI, SQLAlchemy ORM, Pydantic, ReportLab (PDF), OpenPyXL (Excel), PyJWT
  - **Frontend**: React 18, Vite, Tailwind CSS, Lucide Icons, Recharts
  - **Database**: SQLite (Zero-config local run) / MySQL compatible normalized schema

---

## Key Features

1. **Strict Fixed / Frozen Period Protection (Hard Rule #1) 🔒**
   - Freezes specific periods (Data Structures Lab, Student Counselling, Library Research Hour, Sports Sessions, Seminars, Club activities, Lunch).
   - The AI generator pre-locks these slots and optimizes around them. Locked slots are 100% invariant and protected against modification.

2. **NEP 2020 Multidisciplinary / Open Elective Scheduling 🌟**
   - Cross-department cohorts (e.g. CSE, ECE, EEE students taking *Introduction to Data Science* or *Robotics*).
   - Co-schedules shared classes simultaneously in seminar halls while preventing student clashes in parent branch courses.

3. **Intelligent Minimal-Churn Partial Regeneration ⚡**
   - When a faculty member or room becomes unavailable at a specific slot, the system freezes all unaffected slots and reschedules only the disrupted periods without resetting the entire timetable.

4. **15+ Hard Constraint Enforcements & Deterministic Conflict Validator 🛡️**
   - Faculty single booking & availability limits
   - Room single booking, capacity constraints, and laboratory type matching
   - Consecutive multi-period laboratory blocks (2 hours)
   - Independent conflict analyzer providing actionable diagnostic messages

5. **Realistic Demo Dataset & Publication-Grade Document Exports 📊**
   - Pre-seeded with 5 departments (CSE, ECE, MECH, EEE, IT), 42 faculty profiles with individual availability matrices, 28 specialized rooms/labs, and 63 subjects.
   - 1-Click PDF and Excel (.xlsx) schedule downloads for classes, faculty, rooms, and institution.

---

## How to Run Locally in VS Code

### 1. Start the FastAPI Backend
```powershell
cd backend
.\venv\Scripts\activate
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
API Documentation will be available at `http://127.0.0.1:8000/api/docs`.

### 2. Start the React Frontend
```powershell
cd frontend
npm run dev
```
Frontend will be available at `http://localhost:5173`.

### 3. Run AI Constraint Optimization Test Suite
```powershell
.\backend\venv\Scripts\python.exe run_tests.py
```

---

## User Roles & Demo Credentials
- **Admin**: `admin` / `admin123` (Full configuration, timetable generation, fixed period management)
- **Faculty**: `faculty` / `faculty123` (Personal schedule, availability matrix editor)
- **Student**: `student` / `student123` (Class schedule, elective cohort room view)
