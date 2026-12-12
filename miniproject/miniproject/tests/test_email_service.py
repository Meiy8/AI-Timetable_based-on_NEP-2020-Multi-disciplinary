import pytest
from unittest.mock import patch, MagicMock
from app.database.session import SessionLocal
from app.models.user import User
from app.models.notification import NotificationLog, UserEmailSetting
from app.services.email_service import EmailService
from app.config import settings

def test_email_service_unconfigured_simulation_mode():
    """Verify application starts and handles email in safe SIMULATED mode when SMTP is unconfigured."""
    db = SessionLocal()
    try:
        with patch.object(settings, "SMTP_HOST", ""):
            assert EmailService.is_configured() is False
            log = EmailService.send_email(
                db=db,
                recipient_email="test.faculty@institution.edu",
                subject="Test Schedule Notification",
                html_content="<p>Test Content</p>",
                text_content="Test Content",
                event_type="TEST_SIMULATION",
                user_id=1
            )
            assert log is not None
            assert log.status == "SIMULATED"
            assert log.recipient_email == "test.faculty@institution.edu"
            assert "SIMULATED" in log.error_message
    finally:
        db.close()

def test_email_service_duplicate_prevention_idempotency():
    """Verify duplicate notifications for identical idempotency keys are safely suppressed."""
    db = SessionLocal()
    try:
        with patch.object(settings, "SMTP_HOST", ""):
            key = "idemp_test_key_12345"
            log1 = EmailService.send_email(
                db=db,
                recipient_email="faculty@nitas.ac.in",
                subject="First Notification",
                html_content="<p>First</p>",
                text_content="First",
                event_type="LEAVE_ALERT",
                idempotency_key=key
            )
            assert log1.status == "SIMULATED"

            # Immediate second call with identical idempotency key
            log2 = EmailService.send_email(
                db=db,
                recipient_email="faculty@nitas.ac.in",
                subject="Second Notification",
                html_content="<p>Second</p>",
                text_content="Second",
                event_type="LEAVE_ALERT",
                idempotency_key=key
            )
            # Must return the same existing log without inserting a duplicate
            assert log2.id == log1.id
    finally:
        db.close()

def test_email_service_invalid_recipient_format():
    """Verify invalid email formats are caught and logged with FAILED status."""
    db = SessionLocal()
    try:
        log = EmailService.send_email(
            db=db,
            recipient_email="invalid-email-no-at-sign",
            subject="Test",
            html_content="<p>Test</p>",
            text_content="Test",
            event_type="INVALID_EMAIL_TEST"
        )
        assert log.status == "FAILED"
        assert "Invalid recipient" in log.error_message
    finally:
        db.close()

def test_email_service_live_mocked_smtp_success():
    """Verify live SMTP dispatch using mocked smtplib server."""
    db = SessionLocal()
    try:
        with patch.object(settings, "SMTP_HOST", "smtp.testserver.com"), \
             patch.object(settings, "SMTP_PORT", 587), \
             patch.object(settings, "SMTP_USE_TLS", True), \
             patch("smtplib.SMTP") as mock_smtp_cls:

            mock_server = MagicMock()
            mock_smtp_cls.return_value.__enter__.return_value = mock_server

            log = EmailService.send_email(
                db=db,
                recipient_email="verified.user@institution.edu",
                subject="Live Mocked SMTP Test",
                html_content="<p>Live Content</p>",
                text_content="Live Content",
                event_type="LIVE_MOCK_TEST"
            )

            assert log.status == "SENT"
            assert mock_server.sendmail.called
    finally:
        db.close()

def test_email_service_smtp_network_failure_handling():
    """Verify SMTP exceptions are caught safely without crashing the backend."""
    db = SessionLocal()
    try:
        with patch.object(settings, "SMTP_HOST", "smtp.testserver.com"), \
             patch("smtplib.SMTP", side_effect=TimeoutError("Connection timed out")):

            log = EmailService.send_email(
                db=db,
                recipient_email="verified.user@institution.edu",
                subject="Timeout Failure Test",
                html_content="<p>Timeout Content</p>",
                text_content="Timeout Content",
                event_type="TIMEOUT_TEST"
            )

            assert log.status == "FAILED"
            assert "Transmission error" in log.error_message
    finally:
        db.close()

def test_gmail_style_template_rendering():
    """Verify _gmail_style_template outputs pixel-perfect Gmail layout matching user screenshot."""
    # Test Admin layout
    admin_html = EmailService._gmail_style_template(
        role_type="admin",
        subject_title="New Faculty Leave Request Requires Your Attention",
        recipient_salutation="Hello Admin,",
        intro_message="A new faculty leave request has been submitted and requires your approval.",
        details_rows=[
            ("Faculty Name", "Arjun Sharma"),
            ("Subject", "Python"),
            ("Leave Date", "Monday, 28 Apr 2025"),
            ("Reason", "Personal Work (as per request)")
        ],
        action_button_label="View Request",
        action_button_url="http://localhost:5173/",
        icon_type="calendar"
    )
    assert "Admin Notification" in admin_html
    assert "Timetable System" in admin_html
    assert "Arjun Sharma" in admin_html
    assert "View Request" in admin_html
    assert "#dbeafe" in admin_html  # blue badge
    assert "#eff6ff" in admin_html  # blue card

    # Test Faculty layout
    faculty_html = EmailService._gmail_style_template(
        role_type="faculty",
        subject_title="Your Leave Request Has Been Approved",
        recipient_salutation="Dear Arjun Sharma,",
        intro_message="Your leave request has been approved by the Admin.",
        details_rows=[
            ("Leave Date", "Monday, 28 Apr 2025"),
            ("Reason", "Personal Work"),
            ("Replacement Faculty", "Karthik Reddy (for your classes)")
        ],
        icon_type="check"
    )
    assert "Faculty Notification" in faculty_html
    assert "#dcfce7" in faculty_html  # green badge
    assert "#f0fdf4" in faculty_html  # green card

    # Test Student layout
    student_html = EmailService._gmail_style_template(
        role_type="student",
        subject_title="Timetable Update – Change in Classroom",
        recipient_salutation="Hello Rahul,",
        intro_message="There has been a change in your class timetable.",
        details_rows=[
            ("Subject", "DBMS"),
            ("Day & Time", "Monday, 10:00 AM – 11:00 AM"),
            ("New Classroom", "Room 205 (was Room 101)"),
            ("Faculty", "Priya Mehta")
        ],
        icon_type="student"
    )
    assert "Student Notification" in student_html
    assert "#f3e8ff" in student_html  # purple badge
    assert "#faf5ff" in student_html  # purple card

def test_timetable_generation_email_dispatch_to_verified_account():
    """Verify that generating a timetable dispatches Gmail-style notification to verified accounts."""
    db = SessionLocal()
    try:
        # Ensure a verified user setting exists
        admin_setting = db.query(UserEmailSetting).filter(UserEmailSetting.user_id == 1).first()
        if not admin_setting:
            admin_setting = UserEmailSetting(
                user_id=1,
                email="jayabharathc73@gmail.com",
                is_verified=True,
                notify_timetable_changes=True
            )
            db.add(admin_setting)
            db.commit()
        else:
            admin_setting.is_verified = True
            admin_setting.notify_timetable_changes = True
            db.commit()

        # Call notification method
        logs = EmailService.notify_verified_accounts_on_generation(
            db=db,
            version_number=99,
            title="Spring 2025 Master Schedule",
            total_slots=120,
            fitness_score=98.5,
            generated_by="Admin"
        )
        assert len(logs) >= 1
        sent_log = [l for l in logs if l.recipient_email == "jayabharathc73@gmail.com"][0]
        assert sent_log is not None
        assert sent_log.event_type == "TIMETABLE_GENERATED"
        assert "Master Timetable Generated" in sent_log.subject
        assert "Spring 2025 Master Schedule" in sent_log.body
    finally:
        db.close()

