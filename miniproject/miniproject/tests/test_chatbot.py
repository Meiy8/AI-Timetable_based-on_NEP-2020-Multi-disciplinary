import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def get_token(username, password):
    res = client.post("/api/auth/login", json={"username": username, "password": password})
    assert res.status_code == 200
    return res.json()["access_token"]

def test_admin_chatbot_features():
    token = get_token("admin", "admin123")
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Timetable Status query
    res = client.post("/api/chatbot/message", json={"message": "What is the timetable status?"}, headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert "Version" in data["response"] or "Status" in data["response"]
    assert data["intent"] == "timetable_status"

    # 2. Check Conflicts query
    conf_res = client.post("/api/chatbot/message", json={"message": "Are there any conflicts?"}, headers=headers)
    assert conf_res.status_code == 200
    assert "conflict" in conf_res.json()["response"].lower()

    # 3. Check Email Status query
    email_res = client.post("/api/chatbot/message", json={"message": "Check email delivery status"}, headers=headers)
    assert email_res.status_code == 200
    assert "Email" in email_res.json()["response"]

    # 4. Timetable Generation requires confirmation first
    gen_req = client.post("/api/chatbot/message", json={"message": "Generate a new timetable"}, headers=headers)
    assert gen_req.status_code == 200
    gen_data = gen_req.json()
    assert gen_data["requires_confirmation"] is True
    assert gen_data["pending_action"] == "confirm_generate"
    assert "Confirmation Required" in gen_data["response"]

def test_faculty_chatbot_features():
    token = get_token("faculty", "faculty123")
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Today's Timetable
    res = client.post("/api/chatbot/message", json={"message": "Show my timetable today"}, headers=headers)
    assert res.status_code == 200
    assert res.json()["intent"] == "today_timetable"

    # 2. Weekly Timetable
    w_res = client.post("/api/chatbot/message", json={"message": "Show my weekly schedule"}, headers=headers)
    assert w_res.status_code == 200
    assert w_res.json()["intent"] == "weekly_timetable"

    # 3. Leave Status
    l_res = client.post("/api/chatbot/message", json={"message": "What is my leave request status?"}, headers=headers)
    assert l_res.status_code == 200
    assert l_res.json()["intent"] == "leave_status"

    # 4. Download timetable
    d_res = client.post("/api/chatbot/message", json={"message": "Download my timetable"}, headers=headers)
    assert d_res.status_code == 200
    assert d_res.json()["intent"] == "download_timetable"

def test_student_chatbot_features_and_guardrails():
    token = get_token("student", "student123")
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Today's class timetable
    res = client.post("/api/chatbot/message", json={"message": "Show today's class schedule"}, headers=headers)
    assert res.status_code == 200
    assert res.json()["intent"] == "today_timetable"

    # 2. Subjects & Instructors
    s_res = client.post("/api/chatbot/message", json={"message": "What are my subjects and teachers?"}, headers=headers)
    assert s_res.status_code == 200
    assert s_res.json()["intent"] == "subjects"

    # 3. Guardrail check: Student cannot initiate admin actions
    admin_attempt = client.post("/api/chatbot/message", json={"message": "Generate timetable"}, headers=headers)
    assert admin_attempt.status_code == 200
    assert admin_attempt.json()["intent"] == "access_denied"
    assert "Restricted" in admin_attempt.json()["response"]

def test_chatbot_suggestions_endpoint():
    # Test for each role
    for role, user, pwd in [("admin", "admin", "admin123"), ("faculty", "faculty", "faculty123"), ("student", "student", "student123")]:
        token = get_token(user, pwd)
        res = client.get("/api/chatbot/suggestions", headers={"Authorization": f"Bearer {token}"})
        assert res.status_code == 200
        data = res.json()
        assert data["role"] == role
        assert len(data["suggestions"]) >= 4
