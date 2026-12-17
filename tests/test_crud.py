"""Integration CRUD avec un vrai serveur MongoDB."""
from datetime import datetime

import pytest
from pymongo.errors import DuplicateKeyError, WriteError

from backend import crud


def test_create_and_read(analytics_db, student_payload):
    result = crud.create_student(student_payload)
    assert result["student_id"] == "STU999"
    assert isinstance(result["enrollment_date"], datetime)
    assert "_id" not in result
    assert crud.get_student("STU999") == result
    assert analytics_db.students.count_documents({"student_id": "STU999"}) == 1


def test_missing_student(analytics_db):
    assert crud.get_student("MISSING") is None


@pytest.mark.parametrize("field", ["student_id", "email"])
def test_duplicate_student(analytics_db, student_payload, field):
    crud.create_student(student_payload)
    second = {**student_payload, "student_id": "STU998", "email": "other@example.com"}
    second[field] = student_payload[field]
    with pytest.raises(DuplicateKeyError):
        crud.create_student(second)
    assert analytics_db.students.count_documents({}) == 5


def test_update_preserves_identity_and_date(analytics_db, student_payload):
    original = crud.create_student(student_payload)
    updated = crud.update_student("STU999", {"group": "G3", "status": "inactive"})
    assert updated["group"] == "G3"
    assert updated["status"] == "inactive"
    assert updated["student_id"] == original["student_id"]
    assert updated["enrollment_date"] == original["enrollment_date"]


def test_update_unknown(analytics_db):
    assert crud.update_student("MISSING", {"group": "G2"}) is None


def test_update_invalid_group(analytics_db):
    with pytest.raises(WriteError) as exc:
        crud.update_student("TEST001", {"group": "G9"})
    assert exc.value.code == 121
    assert crud.get_student("TEST001")["group"] == "G1"


@pytest.mark.parametrize("kwargs,expected", [
    ({}, ["TEST001", "TEST002", "TEST003", "TEST004"]),
    ({"group": "G2"}, []),
    ({"status": "active"}, ["TEST001", "TEST002", "TEST003"]),
    ({"status": "inactive"}, ["TEST004"]),
    ({"group": "G1", "status": "inactive"}, ["TEST004"]),
    ({"skip": 1, "limit": 2}, ["TEST002", "TEST003"]),
    ({"skip": 4}, []),
])
def test_list_filters_and_pagination(analytics_db, kwargs, expected):
    crud.update_student("TEST004", {"status": "inactive"})
    results = crud.get_students(**kwargs)
    assert [row["student_id"] for row in results] == expected
    assert all("_id" not in row for row in results)


def test_delete_cascade(analytics_db):
    assert crud.delete_student("TEST001") is True
    for name in ("students", "activities", "evaluations"):
        assert analytics_db[name].count_documents({"student_id": "TEST001"}) == 0
        assert analytics_db[name].count_documents({"student_id": "TEST002"}) == 1
    assert analytics_db.courses.count_documents({}) == 1
    assert crud.delete_student("TEST001") is False


def test_delete_student_without_records(analytics_db):
    assert crud.delete_student("TEST004") is True
    assert crud.get_student("TEST004") is None
    assert analytics_db.activities.count_documents({}) == 3


def test_courses_and_chapter_lookup(analytics_db):
    courses = crud.get_courses()
    assert len(courses) == 1
    assert courses[0] == crud.get_chapter_course("TEST_CH01")
    assert courses[0]["chapters"][0]["order"] == 1
    assert "_id" not in courses[0]
    assert crud.get_chapter_course("MISSING") is None


def test_empty_lists(empty_db):
    assert crud.get_students() == []
    assert crud.get_courses() == []


@pytest.mark.parametrize("progress,status", [
    (0, "not_started"), (1, "in_progress"), (99, "in_progress"), (100, "completed"),
])
def test_activity_status_and_upsert(analytics_db, progress, status):
    data = {"progress": progress, "time_spent_minutes": 0 if progress == 0 else 15,
            "attempts": 0 if progress == 0 else 1}
    key = {"student_id": "TEST004", "chapter_id": "TEST_CH01"}
    result = crud.update_activity("TEST004", "TEST_CH01", data)
    assert result["status"] == status
    assert result["course_id"] == "TEST_COURSE"
    assert result["progress"] == progress
    original_id = analytics_db.activities.find_one(key)["_id"]
    updated = crud.update_activity("TEST004", "TEST_CH01", data)
    assert updated == result
    assert analytics_db.activities.count_documents(key) == 1
    assert analytics_db.activities.find_one(key)["_id"] == original_id


@pytest.mark.parametrize("student,chapter", [("MISSING", "TEST_CH01"), ("TEST001", "MISSING")])
def test_activity_invalid_reference(analytics_db, student, chapter):
    assert crud.update_activity(student, chapter, {
        "progress": 30, "time_spent_minutes": 10, "attempts": 1,
    }) is None
    assert analytics_db.activities.count_documents({}) == 3


@pytest.mark.parametrize("score", [0, 10, 17.5, 20])
def test_evaluation_upsert(analytics_db, score):
    result = crud.update_evaluation("TEST004", "TEST_CH01", score)
    assert result["score"] == score
    assert result["max_score"] == 20
    assert result["course_id"] == "TEST_COURSE"
    key = {"student_id": "TEST004", "chapter_id": "TEST_CH01"}
    original_id = analytics_db.evaluations.find_one(key)["_id"]
    assert crud.update_evaluation("TEST004", "TEST_CH01", 12)["score"] == 12
    assert analytics_db.evaluations.count_documents(key) == 1
    assert analytics_db.evaluations.find_one(key)["_id"] == original_id


@pytest.mark.parametrize("student,chapter", [("MISSING", "TEST_CH01"), ("TEST001", "MISSING")])
def test_evaluation_invalid_reference(analytics_db, student, chapter):
    assert crud.update_evaluation(student, chapter, 12) is None
    assert analytics_db.evaluations.count_documents({}) == 3


def test_invalid_score_rejected_by_mongodb(analytics_db):
    with pytest.raises(WriteError) as exc:
        crud.update_evaluation("TEST001", "TEST_CH01", 21)
    assert exc.value.code == 121
    assert analytics_db.evaluations.find_one({"student_id": "TEST001"})["score"] == 4
