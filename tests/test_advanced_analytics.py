import pytest

from backend import advanced_analytics as analytics


# Q10 - Distribution des notes

def test_distribution_total(analytics_db):

    result = analytics.get_score_distribution()

    assert sum(row["count"] for row in result) == 3


@pytest.mark.parametrize("boundary,expected", [
    (0, 1),
    (5, 0),
    (10, 1),
    (12, 0),
    (14, 0),
    (16, 1)
])
def test_distribution_intervals(
    analytics_db, boundary, expected
):

    result = analytics.get_score_distribution()

    distribution = {
        row["_id"]: row["count"]
        for row in result
    }

    assert distribution.get(boundary, 0) == expected


# Q11 - Performance par module

@pytest.mark.parametrize("field,expected", [
    ("average_score", 10.67),
    ("pass_rate", 66.67),
    ("total_evaluations", 3),
    ("course_id", "TEST_COURSE"),
    ("course_title", "Module de test")
])
def test_course_performance(
    analytics_db, field, expected
):

    result = analytics.get_course_performance()

    assert len(result) == 1
    assert result[0][field] == expected


# Q12 - Engagement pedagogique

@pytest.mark.parametrize("field,expected", [
    ("student_count", 3),
    ("average_time", 60),
    ("average_attempts", 2),
    ("average_progress", 56.67),
    ("total_time", 180),
    ("chapter_id", "TEST_CH01")
])
def test_engagement(
    analytics_db, field, expected
):

    result = analytics.get_engagement_statistics()

    assert len(result) == 1
    assert result[0][field] == expected


# Q13 - Evolution mensuelle

@pytest.mark.parametrize("field,expected", [
    ("month", "2026-09"),
    ("average_score", 10.67),
    ("evaluation_count", 3)
])
def test_monthly_performance(
    analytics_db, field, expected
):

    result = analytics.get_monthly_performance()

    assert len(result) == 1
    assert result[0][field] == expected


# Q14 - Risque pedagogique

@pytest.mark.parametrize("student_id,score,level", [
    ("TEST001", 80, "high"),
    ("TEST002", 50, "moderate"),
    ("TEST003", 6, "low"),
    ("TEST004", None, "insufficient_data")
])
def test_risk_calculation(
    analytics_db, student_id, score, level
):

    result = analytics.get_student_risk_analysis()

    students = {
        row["student_id"]: row
        for row in result
    }

    assert students[student_id]["risk_score"] == score

    assert students[student_id]["risk_level"] == level


def test_risk_student_count(analytics_db):

    result = analytics.get_student_risk_analysis()

    assert len(result) == 4


def test_risk_order(analytics_db):

    result = analytics.get_student_risk_analysis()

    scores = [
        row["risk_score"]
        for row in result
        if row["risk_score"] is not None
    ]

    assert scores == sorted(scores, reverse=True)


def test_inactive_student_excluded(analytics_db):

    analytics_db.students.update_one(
        {"student_id": "TEST001"},
        {"$set": {"status": "inactive"}}
    )

    result = analytics.get_student_risk_analysis()

    assert len(result) == 3

    assert all(
        row["student_id"] != "TEST001"
        for row in result
    )


# Q15 - Profil multidimensionnel

@pytest.mark.parametrize("field,expected", [
    ("count", 3),
    ("average", 32 / 3),
    ("minimum", 4),
    ("maximum", 18)
])
def test_evaluation_summary(
    analytics_db, field, expected
):

    result = analytics.get_evaluation_profile()

    assert result["summary"][0][field] == pytest.approx(
        expected
    )


def test_evaluation_standard_deviation(analytics_db):

    from statistics import pstdev

    result = analytics.get_evaluation_profile()

    actual = result["summary"][0]["standard_deviation"]

    assert actual == pytest.approx(
        pstdev([4, 10, 18])
    )


def test_evaluation_success_failure(analytics_db):

    result = analytics.get_evaluation_profile()

    counts = {
        row["_id"]: row["count"]
        for row in result["success_failure"]
    }

    assert counts["passed"] == 2
    assert counts["failed"] == 1


def test_profile_distribution_total(analytics_db):

    result = analytics.get_evaluation_profile()

    assert sum(
        row["count"]
        for row in result["distribution"]
    ) == 3


# Cas limites : collections vides

@pytest.mark.parametrize("function", [
    analytics.get_score_distribution,
    analytics.get_course_performance,
    analytics.get_monthly_performance
])
def test_empty_evaluations(analytics_db, function):

    analytics_db.evaluations.delete_many({})

    assert function() == []


def test_empty_activities(analytics_db):

    analytics_db.activities.delete_many({})

    assert analytics.get_engagement_statistics() == []


def test_empty_students(analytics_db):

    analytics_db.students.delete_many({})

    assert analytics.get_student_risk_analysis() == []