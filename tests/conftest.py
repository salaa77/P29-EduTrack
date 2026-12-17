from uuid import uuid4

import pytest

from backend.database import client, db


@pytest.fixture(scope="session")
def test_db():
    """Creer une base temporaire isolee pour les tests."""

    database_name = f"edutrack_test_{uuid4().hex}"

    assert database_name != db.name
    assert database_name.startswith("edutrack_test_")

    database = client[database_name]

    try:
        for name in [
            "students",
            "courses",
            "activities",
            "evaluations"
        ]:
            options = db[name].options()

            database.create_collection(name, **options)

            for index in db[name].list_indexes():

                if index["name"] == "_id_":
                    continue

                database[name].create_index(
                    list(index["key"].items()),
                    name=index["name"],
                    unique=index.get("unique", False)
                )

        yield database

    finally:
        client.drop_database(database_name)






from datetime import datetime, timezone


@pytest.fixture
def analytics_db(test_db, monkeypatch):

    from backend import advanced_analytics

    database_name = f"edutrack_test_analytics_{uuid4().hex}"

    assert database_name != db.name
    assert database_name.startswith("edutrack_test_")

    database = client[database_name]

    try:

        # Reproduction des validateurs et des index
        for name in [
            "students",
            "courses",
            "activities",
            "evaluations"
        ]:

            database.create_collection(
                name,
                **test_db[name].options()
            )

            for index in test_db[name].list_indexes():

                if index["name"] == "_id_":
                    continue

                database[name].create_index(
                    list(index["key"].items()),
                    name=index["name"],
                    unique=index.get("unique", False)
                )

        # Creation des etudiants fictifs
        students = []

        for i in range(1, 5):

            students.append({
                "student_id": f"TEST{i:03d}",
                "first_name": "Etudiant",
                "last_name": str(i),
                "email": f"test{i}@example.com",
                "group": "G1",
                "status": "active",
                "enrollment_date": datetime(
                    2026, 9, 1,
                    tzinfo=timezone.utc
                )
            })

        database.students.insert_many(students)

        # Creation d'un module
        database.courses.insert_one({
            "course_id": "TEST_COURSE",
            "title": "Module de test",
            "chapters": [
                {
                    "chapter_id": "TEST_CH01",
                    "title": "Chapitre de test",
                    "order": 1
                }
            ]
        })

        # Donnees dont les resultats sont connus
        values = [
            (1, 4, 20, 30, 1),
            (2, 10, 50, 60, 2),
            (3, 18, 100, 90, 3)
        ]

        for i, score, progress, minutes, attempts in values:

            student_id = f"TEST{i:03d}"

            database.activities.insert_one({
                "student_id": student_id,
                "course_id": "TEST_COURSE",
                "chapter_id": "TEST_CH01",
                "progress": progress,
                "time_spent_minutes": minutes,
                "attempts": attempts,
                "status": (
                    "completed"
                    if progress == 100
                    else "in_progress"
                )
            })

            database.evaluations.insert_one({
                "student_id": student_id,
                "course_id": "TEST_COURSE",
                "chapter_id": "TEST_CH01",
                "score": score,
                "max_score": 20,
                "evaluation_date": datetime(
                    2026, 9, i,
                    tzinfo=timezone.utc
                )
            })

        # Redirection des analyses vers la base de test
        monkeypatch.setattr(
            advanced_analytics,
            "db",
            database
        )

        yield database

    finally:

        client.drop_database(database_name)