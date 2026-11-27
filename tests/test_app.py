from app import create_app
import app as app_module

def client():
    return create_app({"TESTING": True}).test_client()

def test_liveness():
    response=client().get("/health/live")
    assert response.status_code == 200
    assert response.json["status"] == "alive"

def test_version_has_student_metadata():
    response=client().get("/api/version")
    assert response.json["roll_no"] == "2301010180"
    assert response.json["app"] == "campus-event-hub"

def test_event_list_returns_json(monkeypatch):
    monkeypatch.setattr(app_module, "list_events", lambda: [{"id": 1, "title": "Demo"}])
    response=client().get("/api/events")
    assert response.status_code == 200
    assert response.json[0]["title"] == "Demo"

def test_invalid_registration_is_rejected():
    response=client().post("/api/register", json={"name":"Aman", "email":"wrong", "event_id":"x"})
    assert response.status_code == 400
