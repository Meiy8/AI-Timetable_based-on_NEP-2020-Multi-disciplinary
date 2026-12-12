import os
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Tuple
from sqlalchemy.orm import Session

from app.config import settings
from app.models.notification import UserEmailSetting, NotificationLog
from app.models.user import User

class EmailService:
    @staticmethod
    def is_configured() -> bool:
        """Returns True if valid SMTP credentials and host are configured."""
        if not settings.SMTP_HOST or not settings.SMTP_HOST.strip():
            return False
        if "gmail" in settings.SMTP_HOST.lower():
            return bool(settings.SMTP_USER and settings.SMTP_PASSWORD and settings.SMTP_USER.strip() and settings.SMTP_PASSWORD.strip())
        return True

    @staticmethod
    def get_smtp_status() -> Dict[str, Any]:
        """Provides status diagnostics for administration without exposing credentials."""
        configured = EmailService.is_configured()
        return {
            "configured": configured,
            "host": settings.SMTP_HOST if configured else "Not Configured (SIMULATED Mode)",
            "port": settings.SMTP_PORT if configured else None,
            "from_email": settings.SMTP_FROM_EMAIL,
            "from_name": settings.SMTP_FROM_NAME,
            "use_tls": settings.SMTP_USE_TLS,
            "use_ssl": settings.SMTP_USE_SSL,
            "mode": "LIVE_SMTP" if configured else "SIMULATED_LOCAL"
        }

    @staticmethod
    def send_email(
        db: Session,
        recipient_email: str,
        subject: str,
        html_content: str,
        text_content: str,
        event_type: str,
        user_id: Optional[int] = None,
        idempotency_key: Optional[str] = None
    ) -> NotificationLog:
        """
        Sends an email or logs a simulated delivery if SMTP is not configured.
        Guarantees idempotency and records outcomes in NotificationLog.
        """
        # 1. Idempotency check: prevent duplicate emails for the same event key within 10 minutes
        if idempotency_key:
            recent_threshold = datetime.utcnow() - timedelta(minutes=10)
            existing = db.query(NotificationLog).filter(
                NotificationLog.idempotency_key == idempotency_key,
                NotificationLog.created_at >= recent_threshold,
                NotificationLog.status.in_(["SENT", "SIMULATED"])
            ).first()
            if existing:
                print(f"[*] Idempotency check: Notification for key {idempotency_key} already sent. Skipping duplicate.")
                return existing

        # Validate recipient email format
        if not recipient_email or "@" not in recipient_email:
            log_entry = NotificationLog(
                user_id=user_id,
                recipient_email=recipient_email or "unknown",
                event_type=event_type,
                subject=subject,
                body=text_content,
                status="FAILED",
                error_message="Invalid recipient email address format",
                idempotency_key=idempotency_key
            )
            db.add(log_entry)
            db.commit()
            db.refresh(log_entry)
            return log_entry

        # 2. Check if SMTP is configured
        if not EmailService.is_configured():
            # Safe simulated delivery: logs in database so testing and local run succeed cleanly
            log_entry = NotificationLog(
                user_id=user_id,
                recipient_email=recipient_email,
                event_type=event_type,
                subject=subject,
                body=text_content,
                status="SIMULATED",
                error_message="SMTP server not configured. Message recorded in SIMULATED mode.",
                idempotency_key=idempotency_key
            )
            db.add(log_entry)
            db.commit()
            db.refresh(log_entry)
            print(f"[SIMULATED EMAIL] To: {recipient_email} | Subject: {subject} (Mode: Offline Simulated)")
            return log_entry

        # 3. Live SMTP dispatch
        message = MIMEMultipart("alternative")
        clean_user = (settings.SMTP_USER or "").strip()
        clean_password = (settings.SMTP_PASSWORD or "").replace(" ", "").strip().strip('"').strip("'")
        from_addr = (settings.SMTP_FROM_EMAIL or clean_user or "noreply@timetable-system.com").strip()
        from_name = settings.SMTP_FROM_NAME or "Timetable System"

        message["Subject"] = Header(subject, "utf-8")
        message["From"] = f"{from_name} <{from_addr}>"
        message["To"] = recipient_email
        message["Reply-To"] = from_addr

        part_plain = MIMEText(text_content, "plain", "utf-8")
        part_html = MIMEText(html_content, "html", "utf-8")
        message.attach(part_plain)
        message.attach(part_html)

        status = "SENT"
        error_msg = None

        try:
            if settings.SMTP_USE_SSL:
                context = ssl.create_default_context()
                with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, context=context, timeout=15) as server:
                    if clean_user and clean_password:
                        server.login(clean_user, clean_password)
                    server.send_message(message, from_addr=from_addr, to_addrs=[recipient_email])
            else:
                with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as server:
                    if settings.SMTP_USE_TLS:
                        context = ssl.create_default_context()
                        server.starttls(context=context)
                    if clean_user and clean_password:
                        server.login(clean_user, clean_password)
                    server.send_message(message, from_addr=from_addr, to_addrs=[recipient_email])
            print(f"[OK] Email SUCCESS: Delivered notification to {recipient_email}")
        except Exception as e:
            status = "FAILED"
            error_msg = f"SMTP Transmission error: {str(e)}"
            print(f"[!] Email send error to {recipient_email}: {error_msg}")
            if "535" in str(e) or "Username and Password not accepted" in str(e) or "Authentication Required" in str(e):
                print(f"[!] HINT: Gmail rejected the password. Please verify you are using your unique 16-character Google App Password from https://myaccount.google.com/apppasswords.")

        log_entry = NotificationLog(
            user_id=user_id,
            recipient_email=recipient_email,
            event_type=event_type,
            subject=subject,
            body=text_content,
            status=status,
            error_message=error_msg,
            idempotency_key=idempotency_key
        )
        db.add(log_entry)
        db.commit()
        db.refresh(log_entry)
        return log_entry

    # -------------------------------------------------------------------------
    # Helper Templates
    # -------------------------------------------------------------------------

    @staticmethod
    def _base_html_template(title: str, preheader: str, body_html: str, action_url: Optional[str] = None, action_label: Optional[str] = None) -> str:
        action_button = ""
        if action_url and action_label:
            action_button = f"""
            <div style="margin-top: 25px; margin-bottom: 25px; text-align: center;">
                <a href="{action_url}" style="background-color: #2563eb; color: #ffffff; padding: 12px 24px; text-decoration: none; border-radius: 8px; font-weight: bold; display: inline-block; font-size: 14px; box-shadow: 0 4px 6px -1px rgba(37, 99, 235, 0.2);">
                    {action_label}
                </a>
            </div>
            """

        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>{title}</title>
            <style>
                body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #f8fafc; color: #1e293b; margin: 0; padding: 0; }}
                .container {{ max-width: 600px; margin: 20px auto; background: #ffffff; border-radius: 12px; overflow: hidden; border: 1px solid #e2e8f0; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05); }}
                .header {{ background-color: #0a1526; padding: 24px; text-align: center; border-bottom: 3px solid #2563eb; }}
                .header h1 {{ color: #ffffff; margin: 0; font-size: 20px; font-weight: 700; letter-spacing: 0.5px; }}
                .header p {{ color: #93c5fd; margin: 5px 0 0 0; font-size: 12px; font-family: monospace; }}
                .content {{ padding: 28px 24px; line-height: 1.6; font-size: 15px; }}
                .card {{ background-color: #f1f5f9; border-left: 4px solid #2563eb; padding: 16px; border-radius: 6px; margin: 18px 0; }}
                .badge {{ display: inline-block; padding: 4px 10px; border-radius: 9999px; font-size: 12px; font-weight: 600; text-transform: uppercase; }}
                .badge-success {{ background-color: #dcfce7; color: #166534; }}
                .badge-warning {{ background-color: #fef3c7; color: #92400e; }}
                .badge-info {{ background-color: #dbeafe; color: #1e40af; }}
                .footer {{ background-color: #f8fafc; padding: 16px; text-align: center; font-size: 12px; color: #64748b; border-top: 1px solid #e2e8f0; }}
            </style>
        </head>
        <body>
            <div style="display:none;font-size:1px;color:#333333;line-height:1px;max-height:0px;max-width:0px;opacity:0;overflow:hidden;">
                {preheader}
            </div>
            <div class="container">
                <div class="header">
                    <h1>AI Timetable Generation System</h1>
                    <p>NEP 2020 Multidisciplinary Academic Platform (SIH25091)</p>
                </div>
                <div class="content">
                    {body_html}
                    {action_button}
                </div>
                <div class="footer">
                    <p>This is an automated notification from the institutional AI Timetable Management System.</p>
                    <p>You can manage your notification preferences anytime from your dashboard settings.</p>
                </div>
            </div>
        </body>
        </html>
        """

    @staticmethod
    def _gmail_style_template(
        role_type: str,
        subject_title: str,
        recipient_salutation: str,
        intro_message: str,
        details_rows: List[Tuple[str, str]],
        action_button_label: Optional[str] = None,
        action_button_url: Optional[str] = None,
        outro_paragraphs: Optional[List[str]] = None,
        icon_type: Optional[str] = None
    ) -> str:
        """
        Renders a pixel-perfect HTML email matching the Gmail screenshot UI:
        - Admin: #dbeafe pill, #eff6ff blue card, calendar icon, blue button
        - Faculty: #dcfce7 pill, #f0fdf4 green card, green check icon
        - Student: #f3e8ff pill, #faf5ff purple card, graduation cap icon
        """
        role_lower = (role_type or "admin").lower()
        if "faculty" in role_lower:
            badge_label = "Faculty Notification"
            badge_bg = "#dcfce7"
            badge_color = "#15803d"
            card_bg = "#f0fdf4"
            card_border = "#dcfce7"
            avatar_bg = "#15803d"
            btn_bg = "#15803d"
            default_icon = "check"
        elif "student" in role_lower:
            badge_label = "Student Notification"
            badge_bg = "#f3e8ff"
            badge_color = "#7e22ce"
            card_bg = "#faf5ff"
            card_border = "#f3e8ff"
            avatar_bg = "#7e22ce"
            btn_bg = "#7e22ce"
            default_icon = "student"
        else:
            badge_label = "Admin Notification"
            badge_bg = "#dbeafe"
            badge_color = "#1d4ed8"
            card_bg = "#eff6ff"
            card_border = "#dbeafe"
            avatar_bg = "#1d4ed8"
            btn_bg = "#1d4ed8"
            default_icon = "calendar"

        icon = icon_type or default_icon
        if icon == "calendar":
            icon_markup = '<div style="width: 44px; height: 44px; background: #dbeafe; border-radius: 10px; display: inline-block; text-align: center; line-height: 44px; font-size: 22px;">&#128197;</div>'
        elif icon == "check":
            icon_markup = '<div style="width: 44px; height: 44px; background: #22c55e; color: #ffffff; border-radius: 50%; display: inline-block; text-align: center; line-height: 44px; font-size: 22px; font-weight: bold;">&#10003;</div>'
        elif icon == "student":
            icon_markup = '<div style="width: 44px; height: 44px; background: #f3e8ff; border-radius: 10px; display: inline-block; text-align: center; line-height: 44px; font-size: 22px;">&#127891;</div>'
        else:
            icon_markup = '<div style="width: 44px; height: 44px; background: #e0e7ff; border-radius: 10px; display: inline-block; text-align: center; line-height: 44px; font-size: 22px;">&#128276;</div>'

        rows_html = ""
        for key, val in details_rows:
            rows_html += f"""
            <tr>
                <td style="padding: 4px 0; color: #4b5563; font-size: 14px; font-weight: 500; width: 150px; vertical-align: top;">{key}</td>
                <td style="padding: 4px 10px; color: #6b7280; font-size: 14px; font-weight: 600; width: 15px; vertical-align: top;">:</td>
                <td style="padding: 4px 0; color: #111827; font-size: 14px; font-weight: 600; vertical-align: top;">{val}</td>
            </tr>
            """

        button_html = ""
        if action_button_label and action_button_url:
            button_html = f"""
            <div style="margin-top: 14px;">
                <a href="{action_button_url}" style="background-color: {btn_bg}; color: #ffffff; padding: 10px 20px; text-decoration: none; border-radius: 6px; font-size: 13px; font-weight: 600; display: inline-block; box-shadow: 0 1px 2px rgba(0,0,0,0.05);">
                    {action_button_label}
                </a>
            </div>
            """

        outros = outro_paragraphs or [
            "Please check your updated timetable in your dashboard for the latest schedule."
        ]
        outro_html = "".join([f'<p style="font-size: 13px; color: #4b5563; margin: 12px 0 0 0; line-height: 1.5;">{p}</p>' for p in outros])

        return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{subject_title}</title>
</head>
<body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #f3f4f6; margin: 0; padding: 24px; color: #1f2937;">
    <div style="max-width: 640px; margin: 0 auto; background: #ffffff; border: 1px solid #e5e7eb; border-radius: 12px; padding: 26px; box-shadow: 0 2px 4px rgba(0,0,0,0.04);">
        <!-- Sender Header & Badge -->
        <table style="width: 100%; border-collapse: collapse; margin-bottom: 18px;">
            <tr>
                <td style="vertical-align: middle; width: 44px;">
                    <div style="width: 38px; height: 38px; background-color: {avatar_bg}; color: #ffffff; border-radius: 50%; text-align: center; line-height: 38px; font-weight: 700; font-size: 17px;">
                        T
                    </div>
                </td>
                <td style="vertical-align: middle; padding-left: 10px;">
                    <div style="font-weight: 700; color: #111827; font-size: 14px;">
                        Timetable System <span style="font-weight: normal; color: #6b7280; font-size: 13px;">&lt;noreply@timetable-system.com&gt;</span>
                    </div>
                    <div style="color: #6b7280; font-size: 12px; margin-top: 2px;">to me &#9662;</div>
                </td>
                <td style="vertical-align: middle; text-align: right;">
                    <span style="background-color: {badge_bg}; color: {badge_color}; padding: 4px 14px; border-radius: 9999px; font-size: 12px; font-weight: 600; display: inline-block;">
                        {badge_label}
                    </span>
                    <div style="color: #9ca3af; font-size: 11px; margin-top: 4px;">Just now</div>
                </td>
            </tr>
        </table>

        <!-- Subject Line -->
        <h2 style="font-size: 19px; font-weight: 700; color: #111827; margin: 0 0 16px 0; letter-spacing: -0.2px;">
            {subject_title}
            <span style="background: #fef08a; color: #854d0e; font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 4px; vertical-align: middle; margin-left: 6px;">Inbox</span>
        </h2>

        <!-- Salutation & Message -->
        <p style="font-size: 15px; color: #111827; margin: 0 0 8px 0; font-weight: 600;">{recipient_salutation}</p>
        <p style="font-size: 14px; color: #4b5563; margin: 0 0 16px 0; line-height: 1.5;">{intro_message}</p>

        <!-- Notification Highlight Card -->
        <div style="background-color: {card_bg}; border: 1px solid {card_border}; border-radius: 12px; padding: 18px 20px; margin: 18px 0;">
            <table style="width: 100%; border-collapse: collapse;">
                <tr>
                    <td style="width: 52px; vertical-align: top; padding-right: 14px;">
                        {icon_markup}
                    </td>
                    <td style="vertical-align: top;">
                        <table style="width: 100%; border-collapse: collapse;">
                            {rows_html}
                        </table>
                        {button_html}
                    </td>
                </tr>
            </table>
        </div>

        <!-- Closing / Outro -->
        {outro_html}
        <p style="font-size: 12px; color: #9ca3af; margin: 16px 0 0 0; border-top: 1px solid #f3f4f6; padding-top: 12px;">
            This is an automated notification from the AI-Based Timetable Generation System.
        </p>
    </div>
</body>
</html>"""

    @staticmethod
    def send_verification_email(
        db: Session,
        user: User,
        recipient_email: str,
        verification_code: str,
        verification_token: str
    ) -> NotificationLog:
        """Sends a verification email with a 6-digit code and direct link."""
        verify_url = f"{settings.FRONTEND_URL}/verify-email?token={verification_token}"
        subject = f"Verification Code: {verification_code} - Timetable System"
        role = (user.role or "faculty").lower()

        details_rows = [
            ("Verification Code", f"{verification_code}"),
            ("Validity", "15 Minutes (Single-Use)"),
            ("Account User", f"{user.full_name} ({user.role.title() if user.role else 'User'})"),
            ("Target Email", recipient_email),
        ]

        html_content = EmailService._gmail_style_template(
            role_type="faculty" if "faculty" in role else ("student" if "student" in role else "admin"),
            subject_title=f"Email Verification Code: {verification_code}",
            recipient_salutation=f"Hello {user.full_name},",
            intro_message=f"You requested to link {recipient_email} to your Timetable System account. Use your 6-digit verification code below:",
            details_rows=details_rows,
            action_button_label="Open Dashboard",
            action_button_url=verify_url,
            outro_paragraphs=[
                f"Enter the 6-digit verification code ({verification_code}) in your Email Settings modal.",
                "If you did not request this verification, you can safely ignore this email."
            ],
            icon_type="check" if "faculty" in role else "calendar"
        )

        text_content = f"""Hello {user.full_name},

Your verification code for the AI Timetable Generation System is:
{verification_code}

This code is valid for 15 minutes and can only be used once.

Target Email: {recipient_email}
Direct verification link: {verify_url}

If you did not request this verification, you can safely ignore this email.
"""
        return EmailService.send_email(
            db=db,
            recipient_email=recipient_email,
            subject=subject,
            html_content=html_content,
            text_content=text_content,
            event_type="VERIFICATION",
            user_id=user.id,
            idempotency_key=f"verify_{user.id}_{verification_code}"
        )

    @staticmethod
    def send_leave_submitted_alert_to_admin(
        db: Session,
        admin_user: User,
        faculty_name: str,
        department_name: str,
        leave_date: str,
        day: str,
        periods_str: str,
        reason: str,
        suggested_replacement: Optional[str]
    ) -> NotificationLog:
        """Sends an alert to the Admin about a newly submitted faculty leave request."""
        admin_setting = db.query(UserEmailSetting).filter(UserEmailSetting.user_id == admin_user.id).first()
        recipient = (admin_setting.email if admin_setting and admin_setting.is_verified else admin_user.email)
        
        # Check preferences if configured
        if admin_setting and not admin_setting.notify_leave_updates:
            print(f"[*] Admin {admin_user.username} has disabled leave notifications. Skipping.")
            return None

        subject = "New Faculty Leave Request Requires Your Attention"
        
        details_rows = [
            ("Faculty Name", faculty_name),
            ("Subject", department_name),
            ("Leave Date", f"{day}, {leave_date}"),
            ("Reason", f"{reason} (as per request)"),
        ]
        if suggested_replacement:
            details_rows.append(("AI Suggestion", suggested_replacement))

        html_content = EmailService._gmail_style_template(
            role_type="admin",
            subject_title="New Faculty Leave Request Requires Your Attention",
            recipient_salutation=f"Hello {admin_user.full_name or 'Admin'},",
            intro_message="A new faculty leave request has been submitted and requires your approval.",
            details_rows=details_rows,
            action_button_label="View Request",
            action_button_url=f"{settings.FRONTEND_URL}/",
            outro_paragraphs=[
                "Please log in to your dashboard to review and take action."
            ],
            icon_type="calendar"
        )

        text_content = f"""Hello {admin_user.full_name},

A new faculty leave request has been submitted and requires your approval.

Faculty Name: {faculty_name}
Subject: {department_name}
Leave Date: {day}, {leave_date}
Reason: {reason}
Suggested Replacement: {suggested_replacement or 'N/A'}

Please log in to your dashboard to review and take action: {settings.FRONTEND_URL}/
"""
        return EmailService.send_email(
            db=db,
            recipient_email=recipient,
            subject=subject,
            html_content=html_content,
            text_content=text_content,
            event_type="LEAVE_SUBMITTED",
            user_id=admin_user.id,
            idempotency_key=f"leave_sub_{faculty_name}_{leave_date}_{periods_str}"
        )

    @staticmethod
    def send_leave_decision_to_faculty(
        db: Session,
        faculty_user: User,
        faculty_name: str,
        leave_date: str,
        status: str,  # APPROVED_REPLACEMENT, MANUAL_ASSIGNED, REJECTED, REGENERATED
        replacement_name: Optional[str] = None,
        admin_notes: Optional[str] = None
    ) -> NotificationLog:
        """Sends notification to Faculty when Admin takes action on their leave request."""
        fac_setting = db.query(UserEmailSetting).filter(UserEmailSetting.user_id == faculty_user.id).first()
        recipient = (fac_setting.email if fac_setting and fac_setting.is_verified else faculty_user.email)

        if fac_setting and not fac_setting.notify_leave_updates:
            return None

        is_approved = status in ("APPROVED_REPLACEMENT", "MANUAL_ASSIGNED", "REGENERATED")
        status_label = "Approved" if is_approved else "Rejected"
        subject = "Your Leave Request Has Been Approved" if is_approved else f"Leave Request Update: {status_label}"
        intro_msg = f"Your leave request for {leave_date} has been approved by the Admin." if is_approved else f"Your leave request for {leave_date} has been reviewed by the administration ({status_label})."

        details_rows = [
            ("Leave Date", leave_date),
            ("Reason", admin_notes or "Personal Work"),
            ("Replacement Faculty", f"{replacement_name} (for your classes)" if replacement_name else "Adjusted"),
        ]

        html_content = EmailService._gmail_style_template(
            role_type="faculty",
            subject_title=subject,
            recipient_salutation=f"Dear {faculty_name},",
            intro_message=intro_msg,
            details_rows=details_rows,
            action_button_label="Open Dashboard",
            action_button_url=f"{settings.FRONTEND_URL}/faculty-dashboard",
            outro_paragraphs=[
                "Your timetable has been updated accordingly. Please check your updated schedule in your dashboard.",
                "If you have any questions, please contact the administration."
            ],
            icon_type="check"
        )

        text_content = f"""Dear {faculty_name},

{intro_msg}

Leave Date: {leave_date}
Reason: {admin_notes or 'Personal Work'}
Replacement Faculty: {replacement_name or 'N/A'}

Check your updated schedule on the Faculty Portal: {settings.FRONTEND_URL}/faculty-dashboard
"""
        return EmailService.send_email(
            db=db,
            recipient_email=recipient,
            subject=subject,
            html_content=html_content,
            text_content=text_content,
            event_type="LEAVE_DECISION",
            user_id=faculty_user.id,
            idempotency_key=f"leave_dec_{faculty_user.id}_{leave_date}_{status}"
        )

    @staticmethod
    def send_replacement_assignment_to_faculty(
        db: Session,
        substitute_user: User,
        substitute_name: str,
        original_faculty_name: str,
        leave_date: str,
        day: str,
        periods_str: str,
        subject_name: str,
        class_name: str,
        room_name: str
    ) -> NotificationLog:
        """Sends notification to substitute faculty about their covering assignment."""
        sub_setting = db.query(UserEmailSetting).filter(UserEmailSetting.user_id == substitute_user.id).first()
        recipient = (sub_setting.email if sub_setting and sub_setting.is_verified else substitute_user.email)

        if sub_setting and not sub_setting.notify_substitutions:
            return None

        subject = f"🔄 Faculty Substitution Duty Assigned: Covering for {original_faculty_name} on {leave_date}"
        preheader = f"You have been assigned to cover classes on {day}, {leave_date} ({periods_str})"

        body_html = f"""
        <h2 style="color: #0f172a; margin-top: 0;">Faculty Substitution Assignment</h2>
        <p>Dear <strong>{substitute_name}</strong>,</p>
        <p>You have been assigned by academic administration to cover scheduled classes for <strong>{original_faculty_name}</strong> on <strong>{leave_date} ({day})</strong>.</p>

        <div class="card">
            <h4 style="margin: 0 0 10px 0; color: #1e3a8a;">Class Coverage Details:</h4>
            <p><strong>Subject:</strong> {subject_name}</p>
            <p><strong>Class / Section:</strong> {class_name}</p>
            <p><strong>Period(s):</strong> {periods_str}</p>
            <p><strong>Classroom / Lab:</strong> {room_name}</p>
            <p><strong>Covering For:</strong> {original_faculty_name}</p>
        </div>

        <p>Your Faculty timetable has been updated automatically to reflect this session.</p>
        """

        text_content = f"""Dear {substitute_name},

You have been assigned substitution duty for {original_faculty_name} on {leave_date} ({day}).
Subject: {subject_name}
Class: {class_name}
Period: {periods_str}
Room: {room_name}

Check your updated schedule on the Faculty Portal: {settings.FRONTEND_URL}/faculty-dashboard
"""
        return EmailService.send_email(
            db=db,
            recipient_email=recipient,
            subject=subject,
            html_content=EmailService._base_html_template(
                title="Substitution Duty Assigned",
                preheader=preheader,
                body_html=body_html,
                action_url=f"{settings.FRONTEND_URL}/faculty-dashboard",
                action_label="View My Schedule"
            ),
            text_content=text_content,
            event_type="REPLACEMENT_ASSIGNED",
            user_id=substitute_user.id,
            idempotency_key=f"sub_assign_{substitute_user.id}_{leave_date}_{periods_str}"
        )

    @staticmethod
    def send_timetable_change_notification(
        db: Session,
        user: User,
        role: str,
        version_number: int,
        changes: List[Dict[str, Any]]
    ) -> Optional[NotificationLog]:
        """
        Sends targeted timetable modification notices to affected faculty or students.
        Respects privacy: students never receive private faculty leave reasons.
        """
        setting = db.query(UserEmailSetting).filter(UserEmailSetting.user_id == user.id).first()
        recipient = (setting.email if setting and setting.is_verified else user.email)

        # Check preferences
        if setting and not setting.notify_timetable_changes:
            return None

        role_lower = (role or "student").lower()
        first_c = changes[0] if changes else {}

        if "student" in role_lower:
            role_type = "student"
            subject = "Timetable Update – Change in Classroom"
            salutation = f"Hello {user.full_name},"
            intro = "There has been a change in your class timetable."
            details_rows = [
                ("Subject", first_c.get("subject_name", "Academic Course")),
                ("Day & Time", f"{first_c.get('day', 'Scheduled Day')}, Period {first_c.get('period', 1)}"),
                ("New Classroom", first_c.get("room_name", "Assigned Room")),
                ("Faculty", first_c.get("faculty_name", "Faculty Instructor"))
            ]
            if len(changes) > 1:
                details_rows.append(("Total Updates", f"{len(changes)} class slots adjusted"))
            action_label = "View Class Timetable"
            action_url = f"{settings.FRONTEND_URL}/my-timetable"
            outros = [
                "Please check your updated timetable in your dashboard for the latest schedule.",
                "If you have any questions, contact your class coordinator."
            ]
            icon_type = "student"
        elif "faculty" in role_lower:
            role_type = "faculty"
            subject = f"Timetable Update – Schedule Adjustment (v{version_number})"
            salutation = f"Dear {user.full_name},"
            intro = "There has been an update to your scheduled classes and assigned lecture slots."
            details_rows = [
                ("Subject", first_c.get("subject_name", "Academic Course")),
                ("Day & Period", f"{first_c.get('day', 'Day')}, Period {first_c.get('period', 1)}"),
                ("Classroom", first_c.get("room_name", "Assigned Room")),
                ("Class / Section", first_c.get("class_name", "Assigned Section"))
            ]
            if len(changes) > 1:
                details_rows.append(("Total Adjustments", f"{len(changes)} periods updated"))
            action_label = "Open Faculty Schedule"
            action_url = f"{settings.FRONTEND_URL}/faculty-dashboard"
            outros = [
                "Your timetable has been updated accordingly. Please check your updated schedule in your dashboard.",
                "If you have any questions, please contact the administration."
            ]
            icon_type = "check"
        else:
            role_type = "admin"
            subject = f"Timetable Published: Version {version_number}"
            salutation = f"Hello {user.full_name or 'Admin'},"
            intro = f"Official Timetable Version {version_number} has been published institution-wide."
            details_rows = [
                ("Version Number", f"Version {version_number}"),
                ("Total Affected Slots", f"{len(changes)} slots modified"),
                ("Target Role", role_lower.title())
            ]
            action_label = "Open Admin Dashboard"
            action_url = f"{settings.FRONTEND_URL}/"
            outros = [
                "All department grids and conflict matrices have been refreshed."
            ]
            icon_type = "calendar"

        html_content = EmailService._gmail_style_template(
            role_type=role_type,
            subject_title=subject,
            recipient_salutation=salutation,
            intro_message=intro,
            details_rows=details_rows,
            action_button_label=action_label,
            action_button_url=action_url,
            outro_paragraphs=outros,
            icon_type=icon_type
        )

        text_content = f"""{salutation}

{intro}

Subject: {first_c.get('subject_name', 'Course')}
Day & Time: {first_c.get('day', '')} Period {first_c.get('period', '')}
Classroom: {first_c.get('room_name', '')}
Faculty: {first_c.get('faculty_name', '')}

Please check your updated schedule on the portal: {action_url}
"""
        return EmailService.send_email(
            db=db,
            recipient_email=recipient,
            subject=subject,
            html_content=html_content,
            text_content=text_content,
            event_type="TIMETABLE_PUBLISHED",
            user_id=user.id,
            idempotency_key=f"tt_pub_{user.id}_v{version_number}"
        )

    @staticmethod
    def send_timetable_generation_notification(
        db: Session,
        user: User,
        version_number: int,
        title: str,
        total_slots: int,
        fitness_score: float,
        generated_by: str = "Admin",
        custom_recipient: Optional[str] = None
    ) -> Optional[NotificationLog]:
        """
        Sends an automated notification every time a timetable is generated or regenerated.
        Matches the pixel-perfect Gmail model requested by the user.
        """
        setting = db.query(UserEmailSetting).filter(UserEmailSetting.user_id == user.id).first()
        recipient = custom_recipient or (setting.email if setting and setting.is_verified else user.email)

        # Skip if preferences explicitly turn off notifications
        if setting and not setting.notify_timetable_changes:
            return None

        role = (user.role or "admin").lower()
        if "faculty" in role:
            role_type = "faculty"
            salutation = f"Dear {user.full_name},"
            action_label = "View My Timetable"
            intro = f"A newly generated institutional timetable (Version {version_number}) has been processed and activated."
            outros = [
                "Your teaching schedule has been refreshed. Please check your dashboard for the latest classes.",
                "If you have any questions, please contact the administration."
            ]
            icon_type = "check"
        elif "student" in role:
            role_type = "student"
            salutation = f"Hello {user.full_name},"
            action_label = "View Class Timetable"
            intro = f"A new class schedule (Version {version_number}) has been generated and published for your academic group."
            outros = [
                "Please check your updated timetable in your dashboard for the latest schedule.",
                "If you have any questions, contact your class coordinator."
            ]
            icon_type = "student"
        else:
            role_type = "admin"
            salutation = f"Hello {user.full_name or 'Admin'},"
            action_label = "View Timetable"
            intro = f"The AI Timetable Generation Engine has successfully created and validated Timetable Version {version_number}."
            outros = [
                "Please log in to your dashboard to review the schedule grid and export PDF/Excel copies."
            ]
            icon_type = "calendar"

        subject = f"Master Timetable Generated – Version {version_number} Active"
        
        details_rows = [
            ("Timetable Title", title or "Master Timetable"),
            ("Version Number", f"Version {version_number}"),
            ("Scheduled Slots", f"{total_slots} periods scheduled"),
            ("Optimization Score", f"{fitness_score}% fitness"),
            ("Constraints Status", "0 Hard Conflicts (Validated)"),
            ("Generated By", generated_by or "Admin")
        ]

        html_content = EmailService._gmail_style_template(
            role_type=role_type,
            subject_title=subject,
            recipient_salutation=salutation,
            intro_message=intro,
            details_rows=details_rows,
            action_button_label=action_label,
            action_button_url=f"{settings.FRONTEND_URL}/",
            outro_paragraphs=outros,
            icon_type=icon_type
        )

        text_content = f"""{salutation}

A new timetable has been generated:
Timetable Title: {title}
Version: {version_number}
Scheduled Slots: {total_slots}
Fitness Score: {fitness_score}%
Status: Conflict-free & Active
Generated By: {generated_by}

View the complete schedule at: {settings.FRONTEND_URL}/
"""
        return EmailService.send_email(
            db=db,
            recipient_email=recipient,
            subject=subject,
            html_content=html_content,
            text_content=text_content,
            event_type="TIMETABLE_GENERATED",
            user_id=user.id,
            idempotency_key=f"tt_gen_{user.id}_v{version_number}"
        )

    @staticmethod
    def notify_verified_accounts_on_generation(
        db: Session,
        version_number: int,
        title: str,
        total_slots: int,
        fitness_score: float,
        generated_by: str = "Admin"
    ) -> List[NotificationLog]:
        """
        Dispatches notification emails to all verified accounts whenever a timetable is generated or regenerated.
        """
        logs = []
        verified_settings = db.query(UserEmailSetting).filter(
            UserEmailSetting.is_verified == True
        ).all()

        for s in verified_settings:
            # Respect notification toggle if configured
            if not s.notify_timetable_changes:
                continue
            user = db.query(User).filter(User.id == s.user_id).first()
            if not user:
                continue
            res = EmailService.send_timetable_generation_notification(
                db=db,
                user=user,
                version_number=version_number,
                title=title,
                total_slots=total_slots,
                fitness_score=fitness_score,
                generated_by=generated_by,
                custom_recipient=s.email
            )
            if res:
                logs.append(res)
        return logs
