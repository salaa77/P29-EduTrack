"""Contrats HTTP de FastAPI : succes, donnees invalides et erreurs MongoDB."""
import pytest
from fastapi.testclient import TestClient
from pymongo.errors import ConnectionFailure, WriteError

from backend import crud
from backend.main import app


@pytest.fixture
def api():
    with TestClient(app) as client:
        yield client


def test_home(api):
    response = api.get("/")
    assert response.status_code == 200
    assert response.json()["application"] == "EduTrack"


def test_health(api, empty_db):
    response = api.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}


def test_openapi_contract(api):
    response = api.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "post" in paths["/students"]
    assert "put" in paths["/activities/{student_id}/{chapter_id}"]
    assert "/analytics/advanced/student-risk" in paths


def test_student_lifecycle(api, analytics_db, student_payload):
    result = api.post("/students", json=student_payload)
    assert result.status_code == 201
    assert result.json()["student_id"] == "STU999"
    assert api.get("/students/STU999").status_code == 200
    update = {k: v for k, v in student_payload.items() if k != "student_id"}
    update["group"] = "G4"
    response = api.put("/students/STU999", json=update)
    assert response.status_code == 200
    assert response.json()["group"] == "G4"
    assert api.delete("/students/STU999").status_code == 200
    assert api.get("/students/STU999").status_code == 404


def test_delete_cascade_api(api, analytics_db):
    response = api.delete("/students/TEST001")
    assert response.status_code == 200
    assert response.json()["student_id"] == "TEST001"
    for name in ("students", "activities", "evaluations"):
        assert analytics_db[name].count_documents({"student_id": "TEST001"}) == 0


@pytest.mark.parametrize("query,expected", [
    ("", ["TEST001", "TEST002", "TEST003", "TEST004"]),
    ("?skip=1&limit=2", ["TEST002", "TEST003"]),
    ("?group=G2", []),
    ("?status=inactive", []),
    ("?group=G1&status=active&limit=1", ["TEST001"]),
])
def test_student_list(api, analytics_db, query, expected):
    response = api.get("/students" + query)
    assert response.status_code == 200
    assert [row["student_id"] for row in response.json()] == expected


@pytest.mark.parametrize("query", ["?group=G9", "?status=unknown", "?skip=-1", "?limit=0", "?limit=201"])
def test_invalid_list_parameters(api, empty_db, query):
    assert api.get("/students" + query).status_code == 422


@pytest.mark.parametrize("field,value", [
    ("student_id", "bad"), ("email", "invalid"), ("group", "G9"), ("first_name", ""),
])
def test_invalid_student_creation(api, analytics_db, student_payload, field, value):
    result = api.post("/students", json={**student_payload, field: value})
    assert result.status_code == 422
    assert analytics_db.students.count_documents({}) == 4


@pytest.mark.parametrize("field", ["student_id", "email"])
def test_duplicate_student_conflict(api, analytics_db, student_payload, field):
    assert api.post("/students", json=student_payload).status_code == 201
    another = {**student_payload, "student_id": "STU998", "email": "other@example.com"}
    another[field] = student_payload[field]
    result = api.post("/students", json=another)
    assert result.status_code == 409
    assert analytics_db.students.count_documents({}) == 5


def test_student_not_found(api, analytics_db, student_payload):
    body = {k: v for k, v in student_payload.items() if k != "student_id"}
    assert api.get("/students/MISSING").status_code == 404
    assert api.put("/students/MISSING", json=body).status_code == 404
    assert api.delete("/students/MISSING").status_code == 404


def test_courses(api, analytics_db):
    response = api.get("/courses")
    assert response.status_code == 200
    assert response.json()[0]["chapters"][0]["chapter_id"] == "TEST_CH01"


def test_activity_update(api, analytics_db):
    response = api.put("/activities/TEST004/TEST_CH01", json={
        "progress": 100, "time_spent_minutes": 45, "attempts": 2,
    })
    assert response.status_code == 200
    assert response.json()["status"] == "completed"
    assert analytics_db.activities.count_documents({"student_id": "TEST004"}) == 1


@pytest.mark.parametrize("progress,minutes,attempts", [(101, 0, 0), (0, 10, 0), (0, 0, 1), (20, -1, 1)])
def test_activity_validation(api, analytics_db, progress, minutes, attempts):
    response = api.put("/activities/TEST004/TEST_CH01", json={
        "progress": progress, "time_spent_minutes": minutes, "attempts": attempts,
    })
    assert response.status_code == 422
    assert analytics_db.activities.count_documents({"student_id": "TEST004"}) == 0


def test_activity_unknown(api, analytics_db):
    assert api.put("/activities/TEST001/MISSING", json={
        "progress": 50, "time_spent_minutes": 10, "attempts": 1,
    }).status_code == 404


def test_evaluation_update(api, analytics_db):
    response = api.put("/evaluations/TEST004/TEST_CH01", json={"score": 14.5})
    assert response.status_code == 200
    assert response.json()["score"] == 14.5
    assert analytics_db.evaluations.count_documents({"student_id": "TEST004"}) == 1


def test_evaluation_invalid_score(api, analytics_db):
    assert api.put("/evaluations/TEST004/TEST_CH01", json={"score": 20.01}).status_code == 422
    assert analytics_db.evaluations.count_documents({"student_id": "TEST004"}) == 0


def test_evaluation_unknown(api, analytics_db):
    assert api.put("/evaluations/MISSING/TEST_CH01", json={"score": 12}).status_code == 404


@pytest.mark.parametrize("path,expected_type", [
    ("overview", dict), ("groups", list), ("chapters", list),
    ("at-risk", list), ("top-students?limit=2", list), ("activity-distribution", list),
    ("students/TEST001", dict), ("students/TEST001/chapters", list),
    ("students/TEST001/evaluations", list),
])
def test_analytics_routes(api, analytics_db, path, expected_type):
    response = api.get("/analytics/" + path)
    assert response.status_code == 200
    assert isinstance(response.json(), expected_type)
    assert response.json()


@pytest.mark.parametrize("suffix", ["", "/chapters", "/evaluations"])
def test_unknown_analytics_student(api, analytics_db, suffix):
    assert api.get("/analytics/students/MISSING" + suffix).status_code == 404


@pytest.mark.parametrize("path", [
    "at-risk?score_threshold=21", "at-risk?progress_threshold=-1", "top-students?limit=101",
])
def test_analytics_validation(api, analytics_db, path):
    assert api.get("/analytics/" + path).status_code == 422


@pytest.mark.parametrize("error,expected", [
    (WriteError("internal-secret", code=121), 422),
    (WriteError("internal-secret", code=2), 503),
    (ConnectionFailure("internal-secret"), 503),
])
def test_database_error_mapping(api, empty_db, monkeypatch, student_payload, error, expected):
    def fail(_data):
        raise error

    monkeypatch.setattr(crud, "create_student", fail)
    response = api.post("/students", json=student_payload)
    assert response.status_code == expected
    assert "detail" in response.json()
    assert "internal-secret" not in response.text
