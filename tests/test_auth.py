from datetime import datetime, timezone
import secrets

import pytest
from pymongo.errors import WriteError, DuplicateKeyError

from backend import auth


def login(client, credentials, email="teacher@example.com"):
    return client.post("/auth/login", json={"email": email, "password": credentials[0]})


@pytest.fixture
def student(browser, analytics_db, credentials):
    for sid in ("TEST001", "TEST002"):
        row = analytics_db.students.find_one({"student_id": sid})
        analytics_db.users.insert_one({
            "email": row["email"], "role": "student", "student_id": sid,
            "student_ref": row["_id"], "active": True, "password_hash": credentials[1],
        })
    assert login(browser, credentials, "test1@example.com").json()["role"] == "student"
    return browser


def test_session_storage_and_logout(browser, credentials, empty_db):
    response = login(browser, credentials)
    assert response.json() == {"email": "teacher@example.com", "role": "teacher"}
    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=strict" in cookie
    token = browser.cookies[auth.COOKIE]
    session = empty_db.sessions.find_one()
    user = empty_db.users.find_one()
    assert user["password_hash"].startswith("$argon2id$")
    assert session["_id"] == auth.digest(token)
    me = browser.get("/auth/me")
    assert me.json() == response.json()
    for value in (credentials[0], token):
        assert value not in str([user, session, me.text, response.text])
    assert credentials[1] not in me.text + response.text
    assert browser.post("/auth/logout").status_code == 200
    assert empty_db.sessions.count_documents({}) == 0
    browser.cookies.set(auth.COOKIE, token)
    assert browser.get("/auth/me").status_code == 401


def test_expired(api, empty_db):
    empty_db.sessions.update_one({}, {"$set": {"expires_at": datetime.now(timezone.utc)}})
    assert api.get("/students").status_code == 401


def test_invalid_and_rate_limit(browser, credentials):
    wrong = secrets.token_urlsafe()
    invalid = login(browser, [wrong])
    assert invalid.status_code == 401 and wrong not in invalid.text
    assert invalid.json() == login(browser, credentials, "missing@example.com").json()
    for _ in range(7):
        assert login(browser, [wrong]).status_code == 401
    assert login(browser, credentials).status_code == 429
    invalid_body = browser.post("/auth/login", json={"password": wrong})
    assert invalid_body.status_code == 422 and wrong not in invalid_body.text


def test_csrf(browser, credentials, student_payload):
    browser.headers.pop("x-edutrack")
    assert login(browser, credentials).status_code == 403
    browser.headers["x-edutrack"] = "1"
    assert login(browser, credentials).status_code == 200
    browser.headers["origin"] = "https://example.org"
    assert browser.post("/students", json=student_payload).status_code == 403
    assert browser.post("/auth/logout").status_code == 403
    assert browser.get("/auth/me").status_code == 200


def test_unauthenticated(browser):
    for path in ["/auth/me", "/auth/me/dashboard", "/analytics/advanced/student-risk",
                 "/students", "/courses", "/analytics/overview"]:
        assert browser.get(path).status_code == 401


def test_student_scope(student, credentials):
    for path in ["/students", "/students/TEST002", "/analytics/students/TEST002",
                 "/analytics/advanced/student-risk", "/analytics/overview"]:
        assert student.get(path).status_code == 403
    assert student.put("/evaluations/TEST001/TEST_CH01", json={"score": 20}).status_code == 403
    assert student.delete("/students/TEST002").status_code == 403
    data = student.get("/auth/me/dashboard?student_id=TEST002")
    assert data.json()["profile"]["student"]["student_id"] == "TEST001"
    assert data.json()["evaluations"][0]["score"] == 4
    assert "TEST002" not in data.text and "risk_score" not in data.text
    assert login(student, credentials, "test2@example.com").status_code == 200
    other = student.get("/auth/me/dashboard")
    assert "TEST001" not in other.text
    assert other.json()["evaluations"][0]["score"] == 10


@pytest.mark.parametrize("change", ["disabled", "inactive", "deleted", "replaced"])
def test_lost_access(student, analytics_db, change, credentials):
    query = {"student_id": "TEST001"}
    if change == "disabled":
        analytics_db.users.update_one(query, {"$set": {"active": False}})
    elif change == "inactive":
        analytics_db.students.update_one(query, {"$set": {"status": "inactive"}})
    else:
        row = analytics_db.students.find_one_and_delete(query)
        if change == "replaced":
            row.pop("_id")
            analytics_db.students.insert_one(row)
    assert student.get("/auth/me/dashboard").status_code == 401
    assert login(student, credentials, "test1@example.com").status_code == 401


def test_native_constraints(api, empty_db):
    assert api.get("/auth/me/dashboard").status_code == 403
    user = empty_db.users.find_one({}, {"_id": 0})
    with pytest.raises(DuplicateKeyError):
        empty_db.users.insert_one(dict(user))
    with pytest.raises(WriteError):
        empty_db.users.insert_one({**user, "email": "new@example.com", "role": "student"})
    with pytest.raises(WriteError):
        empty_db.users.update_one({}, {"$set": {"password_hash": secrets.token_urlsafe()}})
    assert empty_db.sessions.index_information()["expires_at_1"]["expireAfterSeconds"] == 0


def test_provision_twice(analytics_db, credentials, monkeypatch):
    from scripts import init_auth
    monkeypatch.setattr(init_auth, "db", analytics_db)
    monkeypatch.setattr(init_auth, "getpass", lambda _: credentials[0])
    original = list(analytics_db.students.find())
    for _ in range(2):
        init_auth.initialize(analytics_db)
        init_auth.provision("Teacher@example.com")
        for student in original[:2]:
            init_auth.provision(student["email"], student)
    assert list(analytics_db.students.find()) == original
    assert analytics_db.users.count_documents({}) == 3


def test_secure_cookie(browser, credentials, monkeypatch):
    monkeypatch.setattr(auth, "ORIGINS", {"https://localhost"})
    browser.headers["origin"] = "https://localhost"
    assert "secure" in login(browser, credentials).headers["set-cookie"].lower()
