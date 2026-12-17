"""Validation Pydantic, sans connexion MongoDB."""
import pytest
from pydantic import ValidationError

from backend.schemas import ActivityUpdate, EvaluationUpdate, StudentCreate, StudentUpdate


def test_default_status_and_strip(student_payload):
    data = {k: v for k, v in student_payload.items() if k != "status"}
    data["first_name"] = "  Salah  "
    model = StudentCreate(**data)
    assert model.first_name == "Salah"
    assert model.status == "active"


@pytest.mark.parametrize("field,value", [
    ("student_id", "STU12"), ("student_id", "stu001"), ("student_id", "ABC123"),
    ("first_name", "A"), ("last_name", "X" * 51), ("email", "a@b"),
    ("email", "a b@example.com"), ("group", "G5"), ("status", "deleted"),
    ("unexpected", True),
])
def test_invalid_student(student_payload, field, value):
    with pytest.raises(ValidationError):
        StudentCreate(**{**student_payload, field: value})


def test_update_disallows_changing_identifier(student_payload):
    with pytest.raises(ValidationError):
        StudentUpdate(**student_payload)
    data = {k: v for k, v in student_payload.items() if k != "student_id"}
    assert StudentUpdate(**data).group == "G2"


@pytest.mark.parametrize("progress", [0, 100])
def test_activity_boundary(progress):
    model = ActivityUpdate(progress=progress, time_spent_minutes=0, attempts=0)
    assert model.progress == progress


@pytest.mark.parametrize("field,value", [
    ("progress", -1), ("progress", 101), ("progress", 10.5),
    ("time_spent_minutes", -1), ("attempts", -1), ("unexpected", "x"),
])
def test_invalid_activity(field, value):
    with pytest.raises(ValidationError):
        ActivityUpdate(**{**{"progress": 50, "time_spent_minutes": 10, "attempts": 1}, field: value})


@pytest.mark.parametrize("score", [0, 10, 20])
def test_score_boundaries(score):
    assert EvaluationUpdate(score=score).score == score


@pytest.mark.parametrize("score", [-0.01, 20.01, None, "abc", float("nan"), float("inf")])
def test_invalid_score(score):
    with pytest.raises(ValidationError):
        EvaluationUpdate(score=score)
