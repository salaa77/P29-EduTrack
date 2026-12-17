"""Verifier les resultats des agregations avec des valeurs calculees a la main."""
from datetime import datetime, timezone

import pytest

from backend import analytics


def test_overview(analytics_db):
    result = analytics.get_overview()
    assert result == {
        "total_students": 4, "total_courses": 1, "total_activities": 3,
        "total_evaluations": 3, "average_score": 10.67,
        "average_progress": 56.67, "pass_rate": 66.67, "completed_activities": 1,
    }


def test_empty_overview(empty_db):
    result = analytics.get_overview()
    assert len(result) == 8
    assert all(value == 0 for value in result.values())


def test_individual_progress(analytics_db):
    result = analytics.get_student_progress("TEST003")
    assert result["student"]["student_id"] == "TEST003"
    assert "_id" not in result["student"]
    assert result["progress"] == {
        "average_progress": 100, "total_time": 90, "total_attempts": 3,
        "completed_chapters": 1,
    }
    assert result["scores"] == {"average_score": 18, "best_score": 18, "lowest_score": 18}


def test_individual_without_data(analytics_db):
    result = analytics.get_student_progress("TEST004")
    assert result["progress"] == {}
    assert result["scores"] == {}


def test_unknown_student(analytics_db):
    assert analytics.get_student_progress("MISSING") is None


def test_group_statistics(analytics_db):
    assert analytics.get_group_statistics() == [{
        "group": "G1", "student_count": 3, "average_score": 10.67,
        "total_evaluations": 3, "pass_rate": 66.67,
    }]


def test_group_statistics_multiple_groups(analytics_db):
    analytics_db.students.update_one({"student_id": "TEST003"}, {"$set": {"group": "G2"}})
    rows = analytics.get_group_statistics()
    assert [row["group"] for row in rows] == ["G2", "G1"]
    assert rows[0]["average_score"] == 18
    assert rows[1]["average_score"] == 7
    assert rows[1]["pass_rate"] == 50


@pytest.mark.parametrize("score,progress,expected", [
    (10, 50, ["TEST001"]),
    (4, 20, []),
    (0, 0, []),
    (20, 100, ["TEST001", "TEST002", "TEST003"]),
    (11, 0, ["TEST001", "TEST002"]),
    (0, 51, ["TEST001", "TEST002"]),
])
def test_risk_thresholds(analytics_db, score, progress, expected):
    rows = analytics.get_at_risk_students(score, progress)
    assert [row["student_id"] for row in rows] == expected


@pytest.mark.parametrize("limit,expected", [
    (1, ["TEST003"]), (2, ["TEST003", "TEST002"]),
    (10, ["TEST003", "TEST002", "TEST001"]),
])
def test_top_students(analytics_db, limit, expected):
    assert [row["student_id"] for row in analytics.get_top_students(limit)] == expected


def test_top_tie_order(analytics_db):
    analytics_db.evaluations.update_one({"student_id": "TEST002"}, {"$set": {"score": 18}})
    analytics_db.activities.update_one({"student_id": "TEST002"}, {"$set": {
        "progress": 100, "status": "completed",
    }})
    assert [r["student_id"] for r in analytics.get_top_students(2)] == ["TEST002", "TEST003"]


def test_chapter_statistics(analytics_db):
    assert analytics.get_chapter_statistics() == [{
        "course_id": "TEST_COURSE", "course_title": "Module de test",
        "chapter_id": "TEST_CH01", "chapter_title": "Chapitre de test",
        "average_score": 10.67, "average_progress": 56.67, "evaluation_count": 3,
    }]


def test_chapter_without_records(analytics_db):
    analytics_db.courses.update_one({"course_id": "TEST_COURSE"}, {"$push": {"chapters": {
        "chapter_id": "TEST_CH02", "title": "Chapitre vide", "order": 2,
    }}})
    by_id = {r["chapter_id"]: r for r in analytics.get_chapter_statistics()}
    assert by_id["TEST_CH02"]["evaluation_count"] == 0
    assert by_id["TEST_CH02"]["average_score"] is None
    assert by_id["TEST_CH02"]["average_progress"] is None


def test_history_sorted_chronologically(analytics_db):
    # Deuxieme evaluation inseree apres la premiere, mais date plus ancienne.
    analytics_db.courses.update_one({"course_id": "TEST_COURSE"}, {"$push": {"chapters": {
        "chapter_id": "TEST_CH02", "title": "Second chapitre", "order": 2,
    }}})
    analytics_db.evaluations.insert_one({
        "student_id": "TEST001", "course_id": "TEST_COURSE", "chapter_id": "TEST_CH02",
        "score": 12, "max_score": 20,
        "evaluation_date": datetime(2026, 8, 31, tzinfo=timezone.utc),
    })
    history = analytics.get_evaluation_history("TEST001")
    assert [row["chapter_id"] for row in history] == ["TEST_CH02", "TEST_CH01"]
    assert all("_id" not in row for row in history)


def test_activity_distribution(analytics_db):
    assert analytics.get_activity_distribution() == [
        {"status": "in_progress", "count": 2},
        {"status": "completed", "count": 1},
    ]


def test_student_chapters(analytics_db):
    assert analytics.get_student_chapters("TEST001") == [{
        "chapter_id": "TEST_CH01", "chapter_title": "Chapitre de test",
        "course_title": "Module de test", "progress": 20,
        "time_spent_minutes": 30, "attempts": 1, "status": "in_progress",
    }]


@pytest.mark.parametrize("function", [
    analytics.get_group_statistics, analytics.get_at_risk_students,
    analytics.get_top_students, analytics.get_chapter_statistics,
    analytics.get_activity_distribution,
])
def test_empty_aggregation(empty_db, function):
    assert function() == []


@pytest.mark.parametrize("function", [analytics.get_evaluation_history, analytics.get_student_chapters])
def test_student_without_records(analytics_db, function):
    assert function("TEST004") == []
