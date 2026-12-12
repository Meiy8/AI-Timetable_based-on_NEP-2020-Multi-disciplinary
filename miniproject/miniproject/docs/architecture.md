# System Architecture — AI-Based Timetable Generation System (NEP 2020)

## Overview
The **AI-Based Timetable Generation System** (Project ID: SIH25091) is a production-grade academic scheduling platform designed specifically for the multidisciplinary and flexible curriculum structures defined by the **National Education Policy (NEP 2020)**.

---

## High-Level Architectural Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                       Presentation Layer (React 18 + Vite)              │
│  • Dashboard Analytics (Recharts)     • Matrix Availability Editor      │
│  • Interactive Timetable Grid         • 9-Step Generation Visualizer    │
│  • Fixed / Frozen Period Manager      • Conflict Inspector & Exporter   │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │ REST JSON APIs / JWT
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                       FastAPI Application Gateway Layer                 │
│  • Auth & RBAC Security Filter        • Pydantic Input/Output Schemas   │
│  • Domain CRUD & Cohort Mappings      • ReportLab (PDF) & OpenPyXL (XLS)│
└────────────────────────────────────┬────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                     Constraint & Optimization Engine Layer              │
│  ┌─────────────────────────┐               ┌──────────────────────────┐ │
│  │  Fixed Period Processor │               │  OR-Tools CP-SAT Solver  │ │
│  │ 🔒 100% Invariance      │               │  15+ Hard Rules & Softs  │ │
│  └────────────┬────────────┘               └─────────────┬────────────┘ │
│               │                                          │              │
│               ▼                                          ▼              │
│  ┌─────────────────────────┐               ┌──────────────────────────┐ │
│  │  Partial Regenerator    │               │  Conflict Analyzer       │ │
│  │  Minimal Churn Delta    │               │  Deterministic Evaluator │ │
│  └─────────────────────────┘               └──────────────────────────┘ │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                       Persistence Layer (SQLAlchemy ORM)                │
│  • SQLite (Default zero-config) / MySQL (Enterprise compatible)         │
│  • 18 Normalized Tables with Versioning & Audit Logs                    │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Key Subsystems

### 1. Frozen / Fixed Period Subsystem
Ensures that institutional activities (Data Structures Lab, Student Counselling, Library research hours, Sports sessions, Seminars, Club activities) are pre-reserved in the model before variable expansion. The generator guarantees mathematically and post-assertion that zero locked periods are ever mutated or shifted.

### 2. NEP 2020 Multidisciplinary Enrollment Subsystem
Handles course offerings shared across multiple departments (e.g. *Introduction to Data Science* enrolled simultaneously by students from CSE-A, ECE-A, and EEE-A). The solver enforces simultaneous slot locking across all enrolled class groups, preventing student clashes.

### 3. Google OR-Tools CP-SAT Optimization Solver
Employs Boolean Constraint Satisfaction Programming (`cp_model.CpModel`) with parallel worker threads to resolve multidimensional combinatorial scheduling constraints in seconds.

### 4. Intelligent Partial Regeneration Subsystem
When availability updates occur (e.g., a faculty member becomes unavailable on Wednesday Period 4), the partial regenerator freezes unaffected slots and reschedules only the strictly impacted periods, minimizing organizational timetable churn.
