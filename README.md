# AI-Based Timetable Generation System Aligned with NEP 2020

## 📌 Project Overview

The **AI-Based Timetable Generation System** is an intelligent academic scheduling application designed to automate timetable creation for educational institutions while supporting the multidisciplinary education structure introduced by **National Education Policy (NEP) 2020**.

The system uses **Google OR-Tools CP-SAT optimization and constraint programming** to generate efficient, conflict-free timetables based on faculty availability, classroom capacity, subject requirements, student batches, and laboratory sessions.

It also preserves fixed academic activities such as laboratory sessions, counselling hours, and library periods while optimizing the remaining available timetable slots.

## 🎯 Objectives

- Automate manual timetable preparation.
- Minimize faculty, classroom, and student scheduling conflicts.
- Efficiently manage faculty workload and availability.
- Support multidisciplinary subject scheduling under NEP 2020.
- Optimize classroom and laboratory utilization.
- Preserve fixed academic activities.

## ✨ Key Features

- **Automated Timetable Generation:** Generates optimized academic schedules using AI-based optimization.
- **Conflict Detection:** Prevents faculty, classroom, and student timetable clashes.
- **Faculty Management:** Considers faculty availability and workload.
- **Classroom Allocation:** Assigns classrooms based on capacity and requirements.
- **Laboratory Scheduling:** Supports practical sessions and laboratory requirements.
- **NEP 2020 Support:** Accommodates multidisciplinary subjects and student batches.
- **Fixed Period Preservation:** Maintains predefined lab, counselling, and library periods.
- **Multi-Department Support:** Supports scheduling across different departments and student groups.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Google OR-Tools | Timetable optimization |
| CP-SAT Solver | Constraint-based scheduling |
| Constraint Programming | Conflict-free scheduling |
| HTML | Frontend structure (if implemented) |
| CSS | Frontend styling (if implemented) |
| JavaScript | Frontend interactions (if implemented) |

## ⚙️ How It Works

1. **Input Collection:** Collects faculty details, subjects, classrooms, student batches, and time slots.
2. **Constraint Definition:** Defines scheduling rules, availability, workload, and fixed periods.
3. **Optimization:** Uses Google OR-Tools CP-SAT solver to find an efficient timetable.
4. **Conflict Checking:** Checks faculty, classroom, and student scheduling conflicts.
5. **Timetable Generation:** Generates an optimized timetable while preserving fixed activities.
6. **Output:** Provides the final academic timetable.

## 🧠 Optimization Techniques

The system uses Google OR-Tools CP-SAT solver with constraint programming.

**Hard Constraints:**
- A faculty member cannot handle two classes simultaneously.
- A classroom cannot be assigned to multiple sessions at the same time.
- Student batches cannot have overlapping classes.
- Faculty availability must be respected.
- Fixed academic periods must remain unchanged.

**Optimization Goals:**
- Reduce timetable gaps.
- Balance faculty workload.
- Improve classroom utilization.
- Generate efficient academic schedules.

## 🌟 Advantages

- Reduces manual scheduling effort.
- Minimizes timetable conflicts.
- Saves time for academic coordinators.
- Improves resource utilization.
- Supports flexible multidisciplinary education.
- Provides efficient and scalable scheduling.

## 🔮 Future Enhancements

- Integration with college management systems.
- Automated timetable updates.
- Faculty and student timetable dashboards.
- Export timetables as PDF and Excel.
- Cloud-based timetable management.
- Advanced AI-based scheduling improvements.

## 👨‍💻 Project Information

**Project Name:** AI-Based Timetable Generation System Aligned with NEP 2020

**Domain:** Artificial Intelligence / Optimization

**Primary Language:** Python

**Optimization Tool:** Google OR-Tools (CP-SAT)

## 📄 License

This project is developed for academic and educational purposes. A suitable open-source license can be added when publishing the repository.
