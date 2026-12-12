import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database.session import SessionLocal
from app.services.seed_service import seed_database
from app.models.timetable import TimetableVersion, TimetableEntry
from app.models.faculty import Faculty, FacultyLeave
from app.models.student import Student

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    db = SessionLocal()
    seed_database(db)
    db.close()

def test_complete_end_to_end_user_flow():
    """
    Tests the complete end-to-end user flow:
    1. Admin Login
    2. Admin Generates Timetable
    3. Admin Approves & Publishes Timetable
    4. Faculty Login & View Faculty Weekly/Today Timetable
    5. Faculty Submits Leave / Unavailability
    6. AI Suggests Compatible Replacement Faculty
    7. Admin Receives Alert & Approves AI Replacement
    8. Official Timetable is Updated
    9. Student Login & View Published Timetable
    10. Export PDF & Excel for Faculty and Student
    """
    # ----------------------------------------------------
    # 1. Admin Login
    # ----------------------------------------------------
    res = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    assert res.status_code == 200, f"Admin login failed: {res.text}"
    admin_auth = res.json()
    admin_token = admin_auth["access_token"]
    assert admin_auth["user"]["role"] == "admin"
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # ----------------------------------------------------
    # 2. Admin Generates Timetable via AI CP-SAT Engine
    # ----------------------------------------------------
    gen_res = client.post("/api/timetable/generate", json={
        "title": "Official Odd Semester Master Timetable 2026",
        "semester": 5,
        "max_solver_time_seconds": 20
    }, headers=admin_headers)
    assert gen_res.status_code == 200, f"Generation failed: {gen_res.text}"
    gen_data = gen_res.json()
    assert gen_data["success"] is True
    assert gen_data["version_number"] >= 1
    assert gen_data["status"] in ("OPTIMAL", "FEASIBLE", "COMPLETED")

    # ----------------------------------------------------
    # 3. Admin Approves & Publishes Timetable
    # ----------------------------------------------------
    versions_res = client.get("/api/timetable/versions", headers=admin_headers)
    assert versions_res.status_code == 200
    versions = versions_res.json()
    active_ver = next((v for v in versions if v["is_active"]), versions[0])

    pub_res = client.post(f"/api/timetable/versions/{active_ver['id']}/publish", headers=admin_headers)
    assert pub_res.status_code == 200
    pub_data = pub_res.json()
    assert "published" in pub_data["message"].lower()

    # ----------------------------------------------------
    # 4. Faculty Login & View Assigned Timetable
    # ----------------------------------------------------
    fac_login_res = client.post("/api/auth/login", json={"username": "faculty", "password": "faculty123"})
    assert fac_login_res.status_code == 200
    fac_auth = fac_login_res.json()
    fac_token = fac_auth["access_token"]
    assert fac_auth["user"]["role"] == "faculty"
    fac_headers = {"Authorization": f"Bearer {fac_token}"}

    # Faculty Profile
    fac_profile_res = client.get("/api/faculty/profile/me", headers=fac_headers)
    assert fac_profile_res.status_code == 200
    fac_profile = fac_profile_res.json()
    fac_id = fac_profile["id"]
    assert fac_profile["name"] is not None

    # View Faculty Published Timetable
    fac_tt_res = client.get(f"/api/timetable?faculty_id={fac_id}&published_only=true", headers=fac_headers)
    assert fac_tt_res.status_code == 200
    fac_entries = fac_tt_res.json()
    assert len(fac_entries) > 0, "Faculty should have assigned classes in the published timetable"
    for entry in fac_entries:
        assert entry["faculty_id"] == fac_id

    # ----------------------------------------------------
    # 5. Faculty Submits Leave & AI Suggests Replacement
    # ----------------------------------------------------
    first_entry = fac_entries[0]
    leave_payload = {
        "leave_date": "2026-09-28",
        "day": first_entry["day"],
        "is_full_day": False,
        "period_start": first_entry["period"],
        "period_end": first_entry["period"],
        "start_time": "10:00 AM",
        "end_time": "11:00 AM",
        "reason": "Attending State University Academic Board Meeting"
    }
    leave_res = client.post("/api/faculty-leaves", json=leave_payload, headers=fac_headers)
    assert leave_res.status_code == 200, f"Leave submission failed: {leave_res.text}"
    leave_data = leave_res.json()
    assert leave_data["status"] == "PENDING"
    leave_id = leave_data["id"]

    # Check that AI generated a suggested replacement
    assert leave_data["suggested_replacement_name"] is not None or leave_data["suggested_replacement_faculty_id"] is not None

    # ----------------------------------------------------
    # 6. Admin Receives Notification & Approves AI Replacement
    # ----------------------------------------------------
    pending_res = client.get("/api/faculty-leaves/pending", headers=admin_headers)
    assert pending_res.status_code == 200
    pending_list = pending_res.json()
    assert any(p["id"] == leave_id for p in pending_list)

    # View Affected Classes
    affected_res = client.get(f"/api/faculty-leaves/{leave_id}/affected-classes", headers=admin_headers)
    assert affected_res.status_code == 200
    assert affected_res.json()["affected_count"] >= 1

    # Accept AI Suggested Replacement
    accept_res = client.post(f"/api/faculty-leaves/{leave_id}/accept", headers=admin_headers)
    assert accept_res.status_code == 200
    accept_data = accept_res.json()
    assert accept_data["success"] is True

    # ----------------------------------------------------
    # 7. Student Login & View Official Published Timetable
    # ----------------------------------------------------
    stud_login_res = client.post("/api/auth/login", json={"username": "student", "password": "student123"})
    assert stud_login_res.status_code == 200
    stud_auth = stud_login_res.json()
    stud_token = stud_auth["access_token"]
    assert stud_auth["user"]["role"] == "student"
    stud_headers = {"Authorization": f"Bearer {stud_token}"}

    # Student Profile
    stud_profile_res = client.get("/api/students/profile/me", headers=stud_headers)
    assert stud_profile_res.status_code == 200
    stud_profile = stud_profile_res.json()
    assert stud_profile["register_number"] is not None
    assert stud_profile["class_id"] is not None

    # Student Weekly Timetable for their class section
    stud_tt_res = client.get(f"/api/timetable?class_id={stud_profile['class_id']}&published_only=true", headers=stud_headers)
    assert stud_tt_res.status_code == 200
    stud_entries = stud_tt_res.json()
    assert len(stud_entries) > 0, "Student should see all scheduled classes for their section"

    # ----------------------------------------------------
    # 8. Download Exports Check (PDF & Excel)
    # ----------------------------------------------------
    # Faculty Weekly & Daily PDF
    pdf_fac = client.get(f"/api/timetable/export/pdf?faculty_id={fac_id}")
    assert pdf_fac.status_code == 200
    assert pdf_fac.headers["content-type"] == "application/pdf"
    assert len(pdf_fac.content) > 1000

    pdf_fac_today = client.get(f"/api/timetable/export/pdf?faculty_id={fac_id}&day={first_entry['day']}")
    assert pdf_fac_today.status_code == 200
    assert len(pdf_fac_today.content) > 1000

    # Student Weekly & Today Excel / PDF
    excel_stud = client.get(f"/api/timetable/export/excel?class_id={stud_profile['class_id']}")
    assert excel_stud.status_code == 200
    assert len(excel_stud.content) > 1000

    pdf_stud_today = client.get(f"/api/timetable/export/pdf?class_id={stud_profile['class_id']}&day={first_entry['day']}")
    assert pdf_stud_today.status_code == 200
    assert len(pdf_stud_today.content) > 1000
