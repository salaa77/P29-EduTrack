import pytest

from pymongo.errors import ConnectionFailure

from backend.routers import analytics as router_module


@pytest.fixture
def client(api):
    return api


PREFIX = "/analytics/advanced"


@pytest.mark.parametrize("endpoint", [
    "score-distribution",
    "course-performance",
    "engagement",
    "monthly-performance",
    "student-risk",
    "evaluation-profile"
])
def test_advanced_endpoint_status(client, analytics_db, endpoint):

    response = client.get(f"{PREFIX}/{endpoint}")

    assert response.status_code == 200


@pytest.mark.parametrize("endpoint", [
    "score-distribution",
    "course-performance",
    "engagement",
    "monthly-performance",
    "student-risk"
])
def test_endpoint_returns_list(client, analytics_db, endpoint):

    response = client.get(f"{PREFIX}/{endpoint}")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_profile_returns_dictionary(client, analytics_db):

    response = client.get(
        f"{PREFIX}/evaluation-profile"
    )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, dict)
    assert "summary" in data
    assert "distribution" in data
    assert "success_failure" in data


def test_api_course_average(client, analytics_db):

    response = client.get(
        f"{PREFIX}/course-performance"
    )

    assert response.status_code == 200

    assert response.json()[0]["average_score"] == 10.67


def test_api_risk_count(client, analytics_db):

    response = client.get(
        f"{PREFIX}/student-risk"
    )

    assert response.status_code == 200
    assert len(response.json()) == 4


def test_unknown_endpoint(client):

    response = client.get(
        f"{PREFIX}/unknown"
    )

    assert response.status_code == 404


def test_method_not_allowed(client):

    response = client.post(
        f"{PREFIX}/score-distribution"
    )

    assert response.status_code == 405


def test_database_failure(client, monkeypatch):

    def failing_query():

        raise ConnectionFailure(
            "Simulated MongoDB failure"
        )

    monkeypatch.setattr(
        router_module,
        "get_score_distribution",
        failing_query
    )

    response = client.get(
        f"{PREFIX}/score-distribution"
    )

    assert response.status_code == 503

    assert "detail" in response.json()

    assert "Simulated MongoDB failure" not in response.text