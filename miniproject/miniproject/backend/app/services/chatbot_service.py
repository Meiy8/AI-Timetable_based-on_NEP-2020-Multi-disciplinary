import re
from datetime import datetime
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.timetable import TimetableVersion, TimetableEntry, ConflictLog
from app.models.faculty import Faculty, FacultyLeave
from app.models.student import Student
from app.models.subject import Subject
from app.models.room import Room
from app.models.academic import Department, ClassSection
from app.models.notification import UserEmailSetting, NotificationLog
from app.services.email_service import EmailService
from app.ai.conflict_checker import ConflictChecker
from app.ai.timetable_generator import TimetableGeneratorService

DAYS_MAP = {
    0: "Monday",
    1: "Tuesday",
    2: "Wednesday",
    3: "Thursday",
    4: "Friday",
    5: "Saturday",
    6: "Sunday"
}

def get_current_day_name() -> str:
    weekday = datetime.utcnow().weekday()
    return DAYS_MAP.get(weekday, "Monday")

class ChatbotService:
    @staticmethod
    def process_message(
        db: Session,
        user: User,
        message: str,
        confirmation_action: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Main entry point for processing chat messages based on user's authorized role.
        """
        role = (user.role or "student").lower()
        clean_msg = message.strip()
        lower_msg = clean_msg.lower()

        # Handle pending confirmation if user confirmed or clicked confirm
        if confirmation_action:
            if role == "admin" and confirmation_action.startswith("confirm_generate"):
                return ChatbotService._execute_admin_generate(db, user)
            if role == "admin" and confirmation_action.startswith("confirm_publish"):
                ver_id_str = confirmation_action.replace("confirm_publish_", "")
                return ChatbotService._execute_admin_publish(db, user, ver_id_str)

        # Route by authorized role
        if role == "admin":
            return ChatbotService._handle_admin_message(db, user, clean_msg, lower_msg)
        elif role == "faculty":
            return ChatbotService._handle_faculty_message(db, user, clean_msg, lower_msg)
        else:
            return ChatbotService._handle_student_message(db, user, clean_msg, lower_msg)

    # =========================================================================
    # ADMIN INTENT HANDLERS
    # =========================================================================

    @staticmethod
    def _handle_admin_message(db: Session, user: User, msg: str, lower: str) -> Dict[str, Any]:
        # 1. Timetable Generation Confirmation or Trigger
        if any(w in lower for w in ["generate timetable", "run generation", "start generation", "create timetable", "generate schedule"]) or ("generate" in lower and ("timetable" in lower or "schedule" in lower)):
            return {
                "response": "⚠️ **Confirmation Required Before Consequential Operation:**\n\nAre you sure you want to trigger automated AI timetable generation for the semester? This will invoke Google OR-Tools CP-SAT optimization engine to schedule all 63 subjects across 5 departments while strictly enforcing 15+ hard constraints.",
                "intent": "request_generation",
                "requires_confirmation": True,
                "pending_action": "confirm_generate",
                "cards": [{
                    "type": "action_confirmation",
                    "title": "Confirm Timetable Generation",
                    "description": "Trigger CP-SAT Solver (Max runtime: 20 seconds)",
                    "action": "confirm_generate"
                }],
                "quick_replies": ["Yes, generate now", "Cancel", "Check Conflicts First", "Timetable Status"]
            }

        if lower in ["yes, generate now", "confirm generate", "proceed with generation"]:
            return ChatbotService._execute_admin_generate(db, user)

        # 2. Publish Confirmation or Trigger
        if any(w in lower for w in ["publish timetable", "publish version", "publish schedule"]):
            active_ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
            if not active_ver:
                return {
                    "response": "No active timetable found to publish. Please generate a timetable first.",
                    "intent": "publish_error",
                    "quick_replies": ["Generate Timetable", "Check Conflicts"]
                }
            return {
                "response": f"⚠️ **Confirmation Required:**\n\nDo you want to publish **Version {active_ver.version_number}** institution-wide? Publishing will make this schedule active for all faculty and students, and automated change-detection notifications will be dispatched.",
                "intent": "request_publish",
                "requires_confirmation": True,
                "pending_action": f"confirm_publish_{active_ver.id}",
                "cards": [{
                    "type": "action_confirmation",
                    "title": f"Publish Timetable Version {active_ver.version_number}",
                    "description": "Activate institution-wide and notify affected users",
                    "action": f"confirm_publish_{active_ver.id}"
                }],
                "quick_replies": ["Yes, publish now", "Cancel", "Timetable Status"]
            }

        if lower in ["yes, publish now", "confirm publish"]:
            active_ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
            if active_ver:
                return ChatbotService._execute_admin_publish(db, user, str(active_ver.id))

        # 3. Check Conflicts & Validation Results
        if any(w in lower for w in ["conflict", "clash", "validate", "validation", "violation"]):
            active_ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
            if not active_ver:
                return {
                    "response": "There is currently no active timetable version loaded to validate.",
                    "intent": "check_conflicts",
                    "quick_replies": ["Generate Timetable", "Timetable Status"]
                }
            conflicts = db.query(ConflictLog).filter(ConflictLog.version_id == active_ver.id).all()
            if not conflicts:
                return {
                    "response": f"✅ **Zero Conflicts Detected!**\n\nActive Timetable (Version {active_ver.version_number}) has passed all deterministic validation checks with 0 hard conflicts. All faculty availability matrices, room capacities, consecutive 2-hour labs, and fixed frozen slots are strictly satisfied.",
                    "intent": "check_conflicts",
                    "cards": [{
                        "type": "conflicts",
                        "title": f"Validation Report — Version {active_ver.version_number}",
                        "conflicts_count": 0,
                        "status": "PASS",
                        "fitness_score": active_ver.soft_fitness_score
                    }],
                    "quick_replies": ["Publish Timetable", "View Timetable Info", "Pending Leaves"]
                }
            else:
                conflict_items = [f"• **{c.conflict_type}**: {c.description}" for c in conflicts[:5]]
                return {
                    "response": f"⚠️ **{len(conflicts)} Conflict(s) Detected in Version {active_ver.version_number}:**\n\n" + "\n".join(conflict_items),
                    "intent": "check_conflicts",
                    "cards": [{
                        "type": "conflicts",
                        "title": f"Validation Report — {len(conflicts)} Issues Found",
                        "conflicts_count": len(conflicts),
                        "status": "FAIL",
                        "conflicts": [c.description for c in conflicts[:5]]
                    }],
                    "quick_replies": ["Navigate to Conflict Analysis", "Generate Timetable", "Pending Leaves"]
                }

        # 4. Email and Notification Delivery Status
        if any(w in lower for w in ["email status", "notification status", "smtp", "delivery status", "email"]):
            smtp_info = EmailService.get_smtp_status()
            sent_cnt = db.query(NotificationLog).filter(NotificationLog.status == "SENT").count()
            sim_cnt = db.query(NotificationLog).filter(NotificationLog.status == "SIMULATED").count()
            fail_cnt = db.query(NotificationLog).filter(NotificationLog.status == "FAILED").count()

            mode_text = "Live SMTP Connected" if smtp_info["configured"] else "Offline Simulated Mode (Development Safe)"
            return {
                "response": f"📧 **Email Delivery & System Status:**\n\n• **Operating Mode:** {mode_text}\n• **Sender Email:** `{smtp_info['from_email']}`\n• **Total Notifications Sent:** {sent_cnt}\n• **Simulated Deliveries (Local/Dev):** {sim_cnt}\n• **Failed Transmissions:** {fail_cnt}\n\nYou can configure live Gmail SMTP credentials in `.env` (`SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD`).",
                "intent": "email_status",
                "cards": [{
                    "type": "email_status",
                    "title": "Email System Status",
                    "mode": mode_text,
                    "sent": sent_cnt,
                    "simulated": sim_cnt,
                    "failed": fail_cnt
                }],
                "quick_replies": ["Open Email Settings", "Timetable Status", "Check Conflicts"]
            }

        # 5. Timetable Generation Status & Overview
        if any(w in lower for w in ["status", "timetable status", "active version", "version info", "generation status"]):
            active_ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
            if not active_ver:
                return {
                    "response": "ℹ️ No timetable version has been generated yet.",
                    "intent": "timetable_status",
                    "quick_replies": ["Generate Timetable", "View Departments"]
                }
            pub_status = "Published & Active" if active_ver.is_published else "Draft (Unpublished)"
            return {
                "response": f"📊 **Timetable Status Overview:**\n\n• **Active Version:** Version {active_ver.version_number} ({active_ver.title})\n• **Publication State:** {pub_status}\n• **Total Scheduled Slots:** {active_ver.total_slots_scheduled}\n• **Hard Conflicts:** {active_ver.hard_conflicts_count}\n• **Soft Fitness Score:** {active_ver.soft_fitness_score:.1f}%\n• **Fixed Protected Slots:** {active_ver.fixed_periods_count}",
                "intent": "timetable_status",
                "cards": [{
                    "type": "stats",
                    "title": f"Version {active_ver.version_number} Overview",
                    "status": pub_status,
                    "total_slots": active_ver.total_slots_scheduled,
                    "conflicts": active_ver.hard_conflicts_count,
                    "fitness": active_ver.soft_fitness_score
                }],
                "quick_replies": ["Check Conflicts", "Pending Leaves", "Publish Timetable", "Email Status"]
            }

        # 5. Pending Faculty Leave Requests & Replacements
        if any(w in lower for w in ["leave", "pending leave", "faculty leave", "replacement"]):
            leaves = db.query(FacultyLeave).filter(FacultyLeave.status == "PENDING").all()
            if not leaves:
                return {
                    "response": "✅ **No Pending Leave Requests!**\n\nAll faculty leave requests have been reviewed and resolved.",
                    "intent": "pending_leaves",
                    "quick_replies": ["Timetable Status", "Check Conflicts", "Faculty List"]
                }
            leave_rows = []
            for l in leaves[:4]:
                rep_text = f"Suggested: {l.suggested_replacement_name}" if l.suggested_replacement_name else "Manual assignment needed"
                leave_rows.append(f"• **{l.faculty.name if l.faculty else 'Faculty'}** — {l.leave_date} ({l.day}, {l.periods_affected})\n  Reason: {l.reason}\n  AI Recommendation: {rep_text}")
            
            return {
                "response": f"📋 **{len(leaves)} Pending Faculty Leave Request(s):**\n\n" + "\n\n".join(leave_rows),
                "intent": "pending_leaves",
                "cards": [{
                    "type": "leave_list",
                    "title": f"{len(leaves)} Pending Faculty Leave Requests",
                    "count": len(leaves)
                }],
                "quick_replies": ["Navigate to Dashboard", "Check Conflicts", "Email Status"]
            }

        # 6. View Departments, Faculty, Subjects, Rooms, Labs Info
        if any(w in lower for w in ["faculty", "teachers", "staff"]):
            count = db.query(Faculty).count()
            fac_sample = [f.name for f in db.query(Faculty).limit(5).all()]
            return {
                "response": f"👥 **Faculty Information:**\n\n• Total registered faculty: **{count}**\n• Sample profiles: {', '.join(fac_sample)}...\n\nYou can review individual teaching workloads and availability matrices in the Faculty Availability portal.",
                "intent": "view_faculty",
                "quick_replies": ["View Subjects", "View Rooms", "Timetable Status"]
            }

        if any(w in lower for w in ["subject", "course", "elective"]):
            count = db.query(Subject).count()
            elective_count = db.query(Subject).filter(Subject.is_open_elective == True).count()
            lab_count = db.query(Subject).filter(Subject.is_lab == True).count()
            return {
                "response": f"📚 **Subject & Course Directory:**\n\n• Total subjects: **{count}**\n• NEP Multidisciplinary Open Electives: **{elective_count}**\n• Laboratory courses (2-hour blocks): **{lab_count}**\n• Theory courses: **{count - lab_count}**",
                "intent": "view_subjects",
                "quick_replies": ["View Rooms", "Timetable Status", "Check Conflicts"]
            }

        if any(w in lower for w in ["room", "lab", "classroom", "seminar"]):
            count = db.query(Room).count()
            labs = db.query(Room).filter(Room.room_type == "Lab").count()
            seminar = db.query(Room).filter(Room.room_type.in_(["Seminar Hall", "Auditorium"])).count()
            return {
                "response": f"🏛️ **Classroom & Facility Directory:**\n\n• Total designated rooms: **{count}**\n• Specialized computer & science labs: **{labs}**\n• Multidisciplinary seminar halls: **{seminar}**\n• Standard lecture classrooms: **{count - labs - seminar}**",
                "intent": "view_rooms",
                "quick_replies": ["View Subjects", "Timetable Status"]
            }

        # 8. Navigation Requests
        if "navigate" in lower or "go to" in lower or "open" in lower:
            dest = "Dashboard"
            path = "/"
            if "conflict" in lower:
                dest = "Conflict Detection"; path = "/conflicts"
            elif "generate" in lower:
                dest = "Timetable Generator"; path = "/generate"
            elif "availability" in lower:
                dest = "Faculty Availability"; path = "/availability"
            elif "fixed" in lower or "locked" in lower:
                dest = "Fixed Periods"; path = "/fixed-periods"
            elif "report" in lower or "download" in lower:
                dest = "Reports & Exports"; path = "/reports"

            return {
                "response": f"🔗 Click below to navigate directly to **{dest}**:",
                "intent": "navigation",
                "cards": [{
                    "type": "navigation",
                    "title": dest,
                    "url": path
                }],
                "quick_replies": ["Timetable Status", "Check Conflicts", "Pending Leaves"]
            }

        # Default Admin Help
        return {
            "response": f"👋 Hello **{user.full_name}** (Admin).\n\nI am your **AI Timetable Assistant**. I can help you with:\n\n• **Checking timetable status & validation results**\n• **Detecting scheduling conflicts**\n• **Reviewing faculty leave requests & AI replacements**\n• **Initiating timetable generation**\n• **Checking email notification delivery status**\n• **Quick navigation to administrative tools**\n\nWhat would you like to inspect?",
            "intent": "admin_welcome",
            "quick_replies": ["Timetable Status", "Check Conflicts", "Pending Leaves", "Email Status", "Generate Timetable"]
        }

    @staticmethod
    def _execute_admin_generate(db: Session, user: User) -> Dict[str, Any]:
        """Safely executes authorized timetable generation and returns formatted response."""
        try:
            res = TimetableGeneratorService.generate(
                db=db,
                title="AI Optimized Schedule",
                semester=5,
                max_solver_time_seconds=20,
                created_by=user.full_name
            )
            return {
                "response": f"🎉 **Timetable Generation Completed Successfully!**\n\n• **Version Number:** Version {res['version_number']}\n• **Solver Status:** {res['status']}\n• **Solve Duration:** {res['solve_time_seconds']:.2f}s\n• **Scheduled Slots:** {res['total_slots_scheduled']}\n• **Hard Conflicts:** {res['hard_conflicts_count']}\n• **Locked Slots Preserved:** {res['fixed_periods_count']}\n\nYou can now review conflicts or publish this version institution-wide.",
                "intent": "generation_success",
                "cards": [{
                    "type": "generation_result",
                    "title": f"Generation Completed — v{res['version_number']}",
                    "version_number": res['version_number'],
                    "status": res['status'],
                    "conflicts": res['hard_conflicts_count']
                }],
                "quick_replies": ["Check Conflicts", "Publish Timetable", "Timetable Status"]
            }
        except Exception as e:
            return {
                "response": f"❌ Timetable generation encountered an error: {str(e)}",
                "intent": "generation_error",
                "quick_replies": ["Timetable Status", "Check Conflicts"]
            }

    @staticmethod
    def _execute_admin_publish(db: Session, user: User, ver_id_str: str) -> Dict[str, Any]:
        """Safely marks timetable published, runs change detection, and dispatches notifications."""
        try:
            ver_id = int(ver_id_str)
            ver = db.query(TimetableVersion).filter(TimetableVersion.id == ver_id).first()
            if not ver:
                return {"response": "Timetable version not found.", "intent": "publish_error"}

            # Mark active and published
            db.query(TimetableVersion).update({"is_published": False, "is_active": False})
            ver.is_active = True
            ver.is_approved = True
            ver.is_published = True
            ver.published_at = datetime.utcnow()
            ver.published_by = user.full_name
            db.commit()

            # Run change detector to notify affected users
            from app.services.change_detection_service import TimetableChangeDetector
            change_res = TimetableChangeDetector.detect_and_notify_changes(db=db, new_version_id=ver.id)

            return {
                "response": f"🚀 **Timetable Version {ver.version_number} Published Successfully!**\n\n• **Active Institution-wide:** Yes\n• **Changed Periods Detected:** {change_res.get('total_changed_slots', 0)}\n• **Faculty Notified:** {change_res.get('faculty_notified', 0)}\n• **Students Notified:** {change_res.get('students_notified', 0)}\n• **Automated Notifications Dispatched:** {change_res.get('total_notifications_dispatched', 0)}",
                "intent": "publish_success",
                "cards": [{
                    "type": "publish_summary",
                    "title": f"Version {ver.version_number} Published",
                    "notifications_sent": change_res.get('total_notifications_dispatched', 0)
                }],
                "quick_replies": ["Timetable Status", "Check Conflicts", "Email Status"]
            }
        except Exception as e:
            return {"response": f"❌ Publish failed: {str(e)}", "intent": "publish_error"}

    # =========================================================================
    # FACULTY INTENT HANDLERS
    # =========================================================================

    @staticmethod
    def _handle_faculty_message(db: Session, user: User, msg: str, lower: str) -> Dict[str, Any]:
        # Locate faculty record
        faculty = None
        if user.faculty_id:
            faculty = db.query(Faculty).filter(Faculty.id == user.faculty_id).first()
        if not faculty:
            faculty = db.query(Faculty).filter(Faculty.email == user.email).first()

        if not faculty:
            return {
                "response": "⚠️ Faculty profile not linked to your user account. Please contact the administrator.",
                "intent": "faculty_not_found"
            }

        # 1. Today's Timetable
        if any(w in lower for w in ["today", "today's timetable", "today's class", "schedule today"]):
            today_day = get_current_day_name()
            # If weekend, default to Monday for useful schedule preview
            search_day = today_day if today_day not in ["Saturday", "Sunday"] else "Monday"

            ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
            if not ver:
                return {"response": "No active timetable is published currently.", "intent": "today_timetable"}

            entries = db.query(TimetableEntry).filter(
                TimetableEntry.version_id == ver.id,
                TimetableEntry.faculty_id == faculty.id,
                TimetableEntry.day == search_day
            ).order_by(TimetableEntry.period.asc()).all()

            if not entries:
                return {
                    "response": f"🏖️ **No Classes Scheduled for {search_day}!**\n\nYou have no teaching periods assigned on {search_day}. Enjoy your research / preparation time.",
                    "intent": "today_timetable",
                    "quick_replies": ["Weekly Timetable", "Apply for Leave", "My Subjects", "Download Timetable"]
                }

            entry_lines = []
            for e in entries:
                entry_lines.append(f"• **Period {e.period}** | {e.subject.name if e.subject else 'Subject'} | {e.class_section.name if e.class_section else 'Class'} | Room: {e.room.room_number if e.room else 'TBA'}")

            return {
                "response": f"📅 **Your Timetable for {search_day}:**\n\n" + "\n".join(entry_lines),
                "intent": "today_timetable",
                "cards": [{
                    "type": "timetable",
                    "title": f"{faculty.name} — {search_day} Schedule",
                    "entries": [{
                        "period": e.period,
                        "subject": e.subject.name if e.subject else "",
                        "class": e.class_section.name if e.class_section else "",
                        "room": e.room.room_number if e.room else ""
                    } for e in entries]
                }],
                "quick_replies": ["Weekly Timetable", "Apply for Leave", "Download Timetable", "Email Settings"]
            }

        # 2. Weekly Timetable
        if any(w in lower for w in ["week", "weekly", "full timetable", "weekly schedule", "all periods"]):
            ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
            if not ver:
                return {"response": "No active timetable is published currently.", "intent": "weekly_timetable"}

            entries = db.query(TimetableEntry).filter(
                TimetableEntry.version_id == ver.id,
                TimetableEntry.faculty_id == faculty.id
            ).order_by(TimetableEntry.day.asc(), TimetableEntry.period.asc()).all()

            return {
                "response": f"📋 **Weekly Timetable Summary for {faculty.name}:**\n\n• **Total Assigned Sessions:** {len(entries)} periods / week\n• **Department:** {faculty.department.name if faculty.department else 'N/A'}\n• **Designation:** {faculty.designation}\n\nClick below to download your complete weekly grid in official PDF or Excel format.",
                "intent": "weekly_timetable",
                "cards": [{
                    "type": "download",
                    "title": "Weekly Timetable Exports",
                    "pdf_url": f"/api/timetable/export/pdf?faculty_id={faculty.id}",
                    "excel_url": f"/api/timetable/export/excel?faculty_id={faculty.id}"
                }],
                "quick_replies": ["Today's Timetable", "Download Timetable", "Apply for Leave", "Email Settings"]
            }

        # 3. Apply for Leave
        if any(w in lower for w in ["apply for leave", "apply leave", "take leave", "request leave", "unavailability"]):
            # Extract date if mentioned (e.g. 2026-09-28)
            date_match = re.search(r"\b\d{4}-\d{2}-\d{2}\b", msg)
            extracted_date = date_match.group(0) if date_match else "2026-09-28"

            return {
                "response": f"🏖️ **Leave Application Assistant:**\n\nI can submit a leave request on your behalf for **{extracted_date}**.\n\nPlease confirm your preferred leave details below or submit via your dashboard.",
                "intent": "apply_leave_prompt",
                "cards": [{
                    "type": "leave_form",
                    "title": "Submit Faculty Leave Request",
                    "faculty_id": faculty.id,
                    "default_date": extracted_date
                }],
                "quick_replies": [f"Submit Full Day Leave for {extracted_date}", "Check Leave Status", "Today's Timetable"]
            }

        # Handle direct leave submission prompt via chat
        if lower.startswith("submit full day leave for"):
            date_str = lower.replace("submit full day leave for", "").strip()
            from app.schemas.faculty import FacultyLeaveCreate
            from app.routes.faculty_leaves import submit_faculty_leave
            leave_in = FacultyLeaveCreate(
                leave_date=date_str or "2026-09-28",
                is_full_day=True,
                reason="Submitted via AI Chatbot Assistant"
            )
            try:
                res = submit_faculty_leave(leave_in=leave_in, db=db, current_user=user)
                return {
                    "response": f"✅ **Leave Request Submitted Successfully!**\n\n• **Date:** {res.leave_date} ({res.day})\n• **Status:** {res.status}\n• **AI Suggested Substitute:** {res.suggested_replacement_name or 'Pending Admin Review'}\n\nYour application has been logged and the academic administrator has been alerted.",
                    "intent": "leave_submitted",
                    "cards": [{
                        "type": "leave_status",
                        "title": f"Leave Request #{res.id}",
                        "status": res.status,
                        "replacement": res.suggested_replacement_name
                    }],
                    "quick_replies": ["Check Leave Status", "Today's Timetable", "Email Settings"]
                }
            except Exception as e:
                return {"response": f"❌ Could not submit leave: {str(e)}", "intent": "leave_error"}

        # 4. Check Leave Request Status
        if any(w in lower for w in ["leave status", "my leave", "leave request status"]):
            leaves = db.query(FacultyLeave).filter(FacultyLeave.faculty_id == faculty.id).order_by(FacultyLeave.created_at.desc()).limit(3).all()
            if not leaves:
                return {
                    "response": "ℹ️ You have not submitted any leave requests yet.",
                    "intent": "leave_status",
                    "quick_replies": ["Apply for Leave", "Today's Timetable"]
                }
            res_items = []
            for l in leaves:
                rep_str = f" | Substitute: {l.suggested_replacement_name}" if l.suggested_replacement_name else ""
                res_items.append(f"• **{l.leave_date} ({l.day})** — Status: **{l.status}**{rep_str}")

            return {
                "response": "📋 **Your Recent Leave Requests:**\n\n" + "\n".join(res_items),
                "intent": "leave_status",
                "quick_replies": ["Apply for Leave", "Today's Timetable", "Weekly Timetable"]
            }

        # 5. Assigned Subjects & Workload
        if any(w in lower for w in ["my subjects", "assigned subjects", "courses"]):
            subj_names = [fs.subject.name for fs in faculty.assigned_subjects if fs.subject]
            return {
                "response": f"📚 **Your Assigned Subjects:**\n\n• {', '.join(subj_names) if subj_names else 'No subjects currently assigned.'}\n• **Max Periods per Day:** {faculty.max_periods_per_day}\n• **Max Periods per Week:** {faculty.max_periods_per_week}",
                "intent": "assigned_subjects",
                "quick_replies": ["Today's Timetable", "Weekly Timetable", "Download Timetable"]
            }

        # 6. Download Timetable
        if any(w in lower for w in ["download", "export", "pdf", "excel"]):
            return {
                "response": "📥 **Download Your Timetable:**\n\nYou can download your personalized teaching schedule in official publication-grade formats:",
                "intent": "download_timetable",
                "cards": [{
                    "type": "download",
                    "title": "Timetable Downloads",
                    "pdf_url": f"/api/timetable/export/pdf?faculty_id={faculty.id}",
                    "excel_url": f"/api/timetable/export/excel?faculty_id={faculty.id}"
                }],
                "quick_replies": ["Today's Timetable", "Weekly Timetable", "Email Settings"]
            }

        # 7. Email Settings
        if any(w in lower for w in ["email settings", "notification preferences", "notifications", "verify email"]):
            return {
                "response": "⚙️ **Email & Notification Preferences:**\n\nYou can update your verified personal email and customize notifications for timetable updates and substitutions.",
                "intent": "email_settings",
                "cards": [{
                    "type": "action_modal",
                    "title": "Open Email Settings",
                    "action": "open_email_settings"
                }],
                "quick_replies": ["Today's Timetable", "Apply for Leave", "Download Timetable"]
            }

        # Default Faculty Help
        return {
            "response": f"👋 Hello **{faculty.name}**!\n\nI am your **Faculty AI Assistant**. How can I help you today?\n\n• **View Today's & Weekly Schedule**\n• **Submit Leave Requests directly through chat**\n• **Check status of your leave requests & assigned substitutes**\n• **Download official PDF / Excel timetables**\n• **Manage Notification Preferences**",
            "intent": "faculty_welcome",
            "quick_replies": ["Today's Timetable", "Weekly Timetable", "Apply for Leave", "Check Leave Status", "Download Timetable"]
        }

    # =========================================================================
    # STUDENT INTENT HANDLERS
    # =========================================================================

    @staticmethod
    def _handle_student_message(db: Session, user: User, msg: str, lower: str) -> Dict[str, Any]:
        # Guardrail: Prevent students from accessing admin actions or sensitive faculty info
        if any(w in lower for w in ["generate", "conflict", "pending leave", "admin", "delete", "regenerate"]):
            return {
                "response": "🔒 **Access Restricted:**\n\nAdministrative operations, faculty leave logs, and conflict configurations are strictly restricted to authorized staff.",
                "intent": "access_denied",
                "quick_replies": ["Today's Timetable", "Weekly Timetable", "My Subjects", "Download Timetable"]
            }

        # Locate student record
        student = None
        if user.student_id:
            student = db.query(Student).filter(Student.id == user.student_id).first()
        if not student:
            student = db.query(Student).filter(Student.email == user.email).first()

        class_id = (student.class_id if student else (user.class_id or 1))
        class_sec = db.query(ClassSection).filter(ClassSection.id == class_id).first()
        class_name = class_sec.name if class_sec else "CSE Section A"

        # 1. Today's Timetable
        if any(w in lower for w in ["today", "today's timetable", "today's class", "classes today"]):
            today_day = get_current_day_name()
            search_day = today_day if today_day not in ["Saturday", "Sunday"] else "Monday"

            ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
            if not ver:
                return {"response": "No active timetable is published currently.", "intent": "today_timetable"}

            entries = db.query(TimetableEntry).filter(
                TimetableEntry.version_id == ver.id,
                TimetableEntry.class_id == class_id,
                TimetableEntry.day == search_day
            ).order_by(TimetableEntry.period.asc()).all()

            if not entries:
                return {
                    "response": f"🏖️ **No Classes Scheduled for {search_day}!**\n\nEnjoy your holiday / study session.",
                    "intent": "today_timetable",
                    "quick_replies": ["Weekly Timetable", "My Subjects", "Download Timetable"]
                }

            entry_lines = []
            for e in entries:
                entry_lines.append(f"• **Period {e.period}** | {e.subject.name if e.subject else 'Subject'} | Teacher: {e.faculty.name if e.faculty else 'TBA'} | Room: {e.room.room_number if e.room else 'TBA'}")

            return {
                "response": f"📅 **Today's Class Schedule ({search_day} — {class_name}):**\n\n" + "\n".join(entry_lines),
                "intent": "today_timetable",
                "cards": [{
                    "type": "timetable",
                    "title": f"{class_name} — {search_day}",
                    "entries": [{
                        "period": e.period,
                        "subject": e.subject.name if e.subject else "",
                        "faculty": e.faculty.name if e.faculty else "",
                        "room": e.room.room_number if e.room else ""
                    } for e in entries]
                }],
                "quick_replies": ["Weekly Timetable", "My Subjects", "Download Timetable", "Email Settings"]
            }

        # 2. Weekly Timetable
        if any(w in lower for w in ["week", "weekly", "weekly timetable", "weekly schedule"]):
            ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
            if not ver:
                return {"response": "No active timetable is published currently.", "intent": "weekly_timetable"}

            entries = db.query(TimetableEntry).filter(
                TimetableEntry.version_id == ver.id,
                TimetableEntry.class_id == class_id
            ).all()

            return {
                "response": f"📋 **Weekly Timetable for {class_name}:**\n\n• **Total Scheduled Sessions:** {len(entries)} periods / week\n• **Version:** Version {ver.version_number}\n\nYou can download your complete weekly class timetable below.",
                "intent": "weekly_timetable",
                "cards": [{
                    "type": "download",
                    "title": f"Download {class_name} Timetable",
                    "pdf_url": f"/api/timetable/export/pdf?class_id={class_id}",
                    "excel_url": f"/api/timetable/export/excel?class_id={class_id}"
                }],
                "quick_replies": ["Today's Timetable", "Download Timetable", "My Subjects", "Email Settings"]
            }

        # 3. Subjects, Faculty & Rooms
        if any(w in lower for w in ["subject", "faculty", "teachers", "professors", "rooms", "labs"]):
            ver = db.query(TimetableVersion).filter(TimetableVersion.is_active == True).first()
            if not ver:
                return {"response": "No published timetable available.", "intent": "subjects"}

            entries = db.query(TimetableEntry).filter(
                TimetableEntry.version_id == ver.id,
                TimetableEntry.class_id == class_id
            ).all()

            seen = set()
            subj_list = []
            for e in entries:
                if e.subject_id and e.subject_id not in seen:
                    seen.add(e.subject_id)
                    s_name = e.subject.name if e.subject else "Subject"
                    f_name = e.faculty.name if e.faculty else "TBA"
                    r_name = e.room.room_number if e.room else "TBA"
                    subj_list.append(f"• **{s_name}** — Faculty: {f_name} (Room: {r_name})")

            return {
                "response": f"📚 **Subjects & Instructors for {class_name}:**\n\n" + "\n".join(subj_list[:8]),
                "intent": "subjects",
                "quick_replies": ["Today's Timetable", "Weekly Timetable", "Download Timetable"]
            }

        # 4. Download Timetable
        if any(w in lower for w in ["download", "export", "pdf", "excel"]):
            return {
                "response": f"📥 **Download Timetable for {class_name}:**\n\nChoose your preferred format to save your weekly schedule:",
                "intent": "download_timetable",
                "cards": [{
                    "type": "download",
                    "title": f"{class_name} Timetable Export",
                    "pdf_url": f"/api/timetable/export/pdf?class_id={class_id}",
                    "excel_url": f"/api/timetable/export/excel?class_id={class_id}"
                }],
                "quick_replies": ["Today's Timetable", "Weekly Timetable", "Email Settings"]
            }

        # 5. Email Settings
        if any(w in lower for w in ["email settings", "notification", "notifications", "verify email"]):
            return {
                "response": "⚙️ **Email & Notification Preferences:**\n\nConfigure your verified email address to receive immediate alerts whenever class periods or classrooms are rescheduled.",
                "intent": "email_settings",
                "cards": [{
                    "type": "action_modal",
                    "title": "Open Email Settings",
                    "action": "open_email_settings"
                }],
                "quick_replies": ["Today's Timetable", "Weekly Timetable", "Download Timetable"]
            }

        # Default Student Help
        return {
            "response": f"👋 Hello **{user.full_name}**!\n\nI am your **Student AI Assistant** for **{class_name}**.\n\nHere are some things you can ask me:\n\n• **Show Today's Class Timetable**\n• **Show Weekly Timetable**\n• **List Subjects, Instructors & Classrooms**\n• **Download Timetable in PDF or Excel**\n• **Manage Email Notification Settings**",
            "intent": "student_welcome",
            "quick_replies": ["Today's Timetable", "Weekly Timetable", "My Subjects", "Download Timetable", "Email Settings"]
        }
