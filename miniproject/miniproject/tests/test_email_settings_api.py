import pytest
from datetime import datetime, timedelta
from fastapi.testclient import TestClient
from app.main import app
from app.database.session import SessionLocal
from app.models.notification import UserEmailSetting
from app.models.user import User

client = TestClient(app)

def get_auth_headers(username="student", password="student123"):
    res = client.post("/api/auth/login", json={"username": username, "password": password})
    assert res.status_code == 200
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_email_settings_retrieval_and_update():
    headers = get_auth_headers("student", "student123")
    
    # 1. Fetch current settings
    res = client.get("/api/email-settings/me", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert "email" in data
    assert "is_verified" in data
    assert "notify_timetable_changes" in data

    # 2. Update email address and preferences
    update_res = client.put("/api/email-settings/me", json={
        "email": "my.new.personal@gmail.com",
        "notify_timetable_changes": True,
        "notify_substitutions": False
    }, headers=headers)
    assert update_res.status_code == 200
    up_data = update_res.json()
    assert up_data["email"] == "my.new.personal@gmail.com"
    # When email is updated, it must be marked unverified
    assert up_data["is_verified"] is False
    assert up_data["notify_substitutions"] is False

def test_email_verification_lifecycle_and_single_use():
    headers = get_auth_headers("faculty", "faculty123")

    # 1. Request verification code
    req_res = client.post("/api/email-settings/request-verification", json={
        "email": "faculty.personal@nitas.ac.in"
    }, headers=headers)
    assert req_res.status_code == 200
    req_data = req_res.json()
    assert req_data["success"] is True

    # 2. Retrieve generated code from database for testing
    db = SessionLocal()
    fac_user = db.query(User).filter(User.username == "faculty").first()
    setting = db.query(UserEmailSetting).filter(UserEmailSetting.user_id == fac_user.id).first()
    code = setting.verification_code
    assert code is not None
    assert len(code) == 6
    db.close()

    # 3. Test verification with wrong code fails
    fail_res = client.post("/api/email-settings/verify", json={"code": "000000"}, headers=headers)
    assert fail_res.status_code == 400
    assert "Incorrect verification code" in fail_res.text

    # 4. Test verification with valid code succeeds
    succ_res = client.post("/api/email-settings/verify", json={"code": code}, headers=headers)
    assert succ_res.status_code == 200
    assert succ_res.json()["is_verified"] is True

    # 5. Verify single-use: same code cannot be used again
    reuse_res = client.post("/api/email-settings/verify", json={"code": code}, headers=headers)
    assert reuse_res.status_code == 400

def test_email_verification_expiry():
    headers = get_auth_headers("student", "student123")

    # Request code
    client.post("/api/email-settings/request-verification", json={"email": "expire.test@student.edu"}, headers=headers)

    # Force expiration in database
    db = SessionLocal()
    stud_user = db.query(User).filter(User.username == "student").first()
    setting = db.query(UserEmailSetting).filter(UserEmailSetting.user_id == stud_user.id).first()
    setting.verification_expires_at = datetime.utcnow() - timedelta(minutes=5)
    code = setting.verification_code
    db.commit()
    db.close()

    # Attempt verification with expired code
    exp_res = client.post("/api/email-settings/verify", json={"code": code}, headers=headers)
    assert exp_res.status_code == 400
    assert "expired" in exp_res.text.lower()

def test_system_status_admin_authorization():
    admin_headers = get_auth_headers("admin", "admin123")
    student_headers = get_auth_headers("student", "student123")

    # Admin can view system email diagnostics
    admin_res = client.get("/api/email-settings/system-status", headers=admin_headers)
    assert admin_res.status_code == 200
    data = admin_res.json()
    assert "mode" in data
    assert "total_sent" in data

    # Students must be forbidden from accessing system-wide email diagnostics
    stud_res = client.get("/api/email-settings/system-status", headers=student_headers)
    assert stud_res.status_code == 403
