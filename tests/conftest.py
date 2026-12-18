"""Fixtures MongoDB : aucune ecriture dans la base de demonstration."""
from contextlib import contextmanager
from datetime import datetime, timezone
from unittest.mock import patch
from uuid import uuid4

import pytest
import secrets
from fastapi.testclient import TestClient
from backend import auth
from scripts.init_auth import initialize

from backend import advanced_analytics, analytics, crud, integrity, main
from backend.database import client, db
from scripts import init_db


@contextmanager
def temporary_database():
    """Initialiser depuis le code versionne, meme sur un serveur vide."""
    name = f"edutrack_test_{uuid4().hex}"
    if name == db.name or not name.startswith("edutrack_test_"):
        raise RuntimeError("Nom de base de test non autorise")
    database = client[name]
    client.admin.command("ping")
    try:
        # Les fonctions d'initialisation ne doivent jamais viser edutrack_db.
        with patch.object(init_db, "db", database):
            init_db.create_collections()
            init_db.create_indexes()
        yield database
    finally:
        client.drop_database(name)


@pytest.fixture(scope="session")
def test_db():
    """Base dediee aux tests des validateurs et index existants."""
    with temporary_database() as database:
        yield database


@pytest.fixture
def empty_db(monkeypatch):
    """Base vierge par test + redirection de tous les acces applicatifs."""
    with temporary_database() as database:
        with monkeypatch.context() as m:
            for module in (advanced_analytics, analytics, crud, integrity, main, auth):
                m.setattr(module, "db", database)
            yield database


@pytest.fixture
def analytics_db(empty_db):
    """Jeu deterministe : quatre etudiants, dont un sans donnees."""
    database = empty_db
    database.students.insert_many([
        {
            "student_id": f"TEST{i:03d}",
            "first_name": "Etudiant",
            "last_name": str(i),
            "email": f"test{i}@example.com",
            "group": "G1",
            "status": "active",
            "enrollment_date": datetime(2026, 9, 1, tzinfo=timezone.utc),
        }
        for i in range(1, 5)
    ])
    database.courses.insert_one({
        "course_id": "TEST_COURSE",
        "title": "Module de test",
        "chapters": [{"chapter_id": "TEST_CH01", "title": "Chapitre de test", "order": 1}],
    })
    for i, score, progress, minutes, attempts in [
        (1, 4, 20, 30, 1), (2, 10, 50, 60, 2), (3, 18, 100, 90, 3)
    ]:
        reference = {
            "student_id": f"TEST{i:03d}",
            "course_id": "TEST_COURSE",
            "chapter_id": "TEST_CH01",
        }
        database.activities.insert_one({
            **reference, "progress": progress, "time_spent_minutes": minutes,
            "attempts": attempts, "status": "completed" if progress == 100 else "in_progress",
        })
        database.evaluations.insert_one({
            **reference, "score": score, "max_score": 20,
            "evaluation_date": datetime(2026, 9, i, tzinfo=timezone.utc),
        })
    return database


@pytest.fixture
def student_payload():
    return {
        "student_id": "STU999", "first_name": "Salah", "last_name": "Test",
        "email": "stu999@example.com", "group": "G2", "status": "active",
    }


@pytest.fixture(scope="session")
def credentials():
    password = secrets.token_urlsafe(24)
    return password, auth.hasher.hash(password)


@pytest.fixture
def browser(empty_db, credentials):
    initialize(empty_db)
    empty_db.users.insert_one({
        "email": "teacher@example.com", "role": "teacher", "active": True,
        "password_hash": credentials[1],
    })
    with TestClient(main.app, headers={
        "Origin": "http://localhost:5173", "X-EduTrack": "1"
    }) as client:
        yield client


@pytest.fixture
def api(browser, credentials):
    result = browser.post("/auth/login", json={
        "email": "teacher@example.com", "password": credentials[0],
    })
    assert result.status_code == 200
    return browser
