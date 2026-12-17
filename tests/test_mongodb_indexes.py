from datetime import datetime, timezone
from uuid import uuid4

import pytest
from pymongo.errors import DuplicateKeyError


@pytest.mark.parametrize("collection,index_name", [
    ("students", "student_id_1"),
    ("students", "email_1"),
    ("courses", "course_id_1"),
    ("courses", "chapters.chapter_id_1"),
    ("activities", "student_id_1_chapter_id_1"),
    ("evaluations", "student_id_1_chapter_id_1")
])
def test_unique_indexes(test_db, collection, index_name):

    indexes = test_db[collection].index_information()

    assert index_name in indexes
    assert indexes[index_name]["unique"] is True


def make_student(student_id, email):

    return {
        "student_id": student_id,
        "first_name": "Test",
        "last_name": "Student",
        "email": email,
        "group": "G1",
        "status": "active",
        "enrollment_date": datetime.now(timezone.utc)
    }


def test_duplicate_student_id(test_db):

    uid = uuid4().hex

    test_db.students.insert_one(
        make_student(uid, f"{uid}@example.com")
    )

    with pytest.raises(DuplicateKeyError):

        test_db.students.insert_one(
            make_student(uid, f"other_{uid}@example.com")
        )


def test_duplicate_email(test_db):

    uid = uuid4().hex
    email = f"{uid}@example.com"

    test_db.students.insert_one(
        make_student(uid, email)
    )

    with pytest.raises(DuplicateKeyError):

        test_db.students.insert_one(
            make_student(f"other_{uid}", email)
        )


def test_duplicate_chapter_between_courses(test_db):

    uid = uuid4().hex

    chapter = {
        "chapter_id": f"CH_{uid}",
        "title": "Chapitre de test",
        "order": 1
    }

    test_db.courses.insert_one({
        "course_id": f"COURSE_A_{uid}",
        "title": "Module A",
        "chapters": [chapter]
    })

    with pytest.raises(DuplicateKeyError):

        test_db.courses.insert_one({
            "course_id": f"COURSE_B_{uid}",
            "title": "Module B",
            "chapters": [chapter]
        })


def test_duplicate_activity(test_db):

    uid = uuid4().hex

    activity = {
        "student_id": uid,
        "course_id": "CRS001",
        "chapter_id": "CH01",
        "progress": 50,
        "time_spent_minutes": 30,
        "attempts": 2,
        "status": "in_progress"
    }

    test_db.activities.insert_one(activity.copy())

    with pytest.raises(DuplicateKeyError):

        test_db.activities.insert_one(activity.copy())