from datetime import datetime
from uuid import uuid4

import pytest
from pymongo.errors import WriteError


def make_activity(progress, status):

    return {
        "student_id": f"TEST_{uuid4().hex}",
        "course_id": "CRS001",
        "chapter_id": "CH01",
        "progress": progress,
        "time_spent_minutes": 30,
        "attempts": 1,
        "status": status
    }


# 7 cas de progression valide
@pytest.mark.parametrize("progress,status", [
    (0, "not_started"),
    (1, "in_progress"),
    (25, "in_progress"),
    (50, "in_progress"),
    (75, "in_progress"),
    (99, "in_progress"),
    (100, "completed")
])
def test_valid_activity(test_db, progress, status):

    result = test_db.activities.insert_one(
        make_activity(progress, status)
    )

    assert result.acknowledged


# 8 cas de progression invalide
@pytest.mark.parametrize("progress,status", [
    (0, "completed"),
    (0, "in_progress"),
    (20, "completed"),
    (50, "not_started"),
    (100, "in_progress"),
    (100, "not_started"),
    (-1, "not_started"),
    (101, "completed")
])
def test_invalid_activity(test_db, progress, status):

    with pytest.raises(WriteError) as error:

        test_db.activities.insert_one(
            make_activity(progress, status)
        )

    assert error.value.code == 121


# 5 cas de notes valides
@pytest.mark.parametrize("score", [
    0, 5.5, 10, 15.75, 20
])
def test_valid_score(test_db, score):

    document = {
        "student_id": f"TEST_{uuid4().hex}",
        "course_id": "CRS001",
        "chapter_id": "CH01",
        "score": score,
        "max_score": 20,
        "evaluation_date": datetime.now()
    }

    result = test_db.evaluations.insert_one(document)

    assert result.acknowledged


# 6 cas de notes invalides
@pytest.mark.parametrize("score", [
    -1, -0.01, 20.01, 21, "15", None
])
def test_invalid_score(test_db, score):

    document = {
        "student_id": f"TEST_{uuid4().hex}",
        "course_id": "CRS001",
        "chapter_id": "CH01",
        "score": score,
        "max_score": 20,
        "evaluation_date": datetime.now()
    }

    with pytest.raises(WriteError) as error:

        test_db.evaluations.insert_one(document)

    assert error.value.code == 121


# 1 cas de module valide
def test_valid_course(test_db):

    uid = uuid4().hex

    result = test_db.courses.insert_one({
        "course_id": f"TEST_{uid}",
        "title": "Module de test",
        "chapters": [
            {
                "chapter_id": f"CH01_{uid}",
                "title": "Chapitre 1",
                "order": 1
            },
            {
                "chapter_id": f"CH02_{uid}",
                "title": "Chapitre 2",
                "order": 2
            }
        ]
    })

    assert result.acknowledged


# 2 cas de chapitres dupliques
@pytest.mark.parametrize("chapter_id,order", [
    ("CH01", 2),
    ("CH02", 1)
])
def test_duplicate_chapters(test_db, chapter_id, order):

    document = {
        "course_id": f"TEST_{uuid4().hex}",
        "title": "Module invalide",
        "chapters": [
            {
                "chapter_id": "CH01",
                "title": "Chapitre 1",
                "order": 1
            },
            {
                "chapter_id": chapter_id,
                "title": "Chapitre 2",
                "order": order
            }
        ]
    }

    with pytest.raises(WriteError) as error:

        test_db.courses.insert_one(document)

    assert error.value.code == 121


# 1 cas de module sans chapitre
def test_empty_chapters(test_db):

    with pytest.raises(WriteError) as error:

        test_db.courses.insert_one({
            "course_id": f"TEST_{uuid4().hex}",
            "title": "Module vide",
            "chapters": []
        })

    assert error.value.code == 121