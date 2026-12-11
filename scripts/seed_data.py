
import random
from datetime import datetime, timedelta

from faker import Faker
from pymongo import UpdateOne

from backend.database import db


# Configuration de la generation
fake = Faker("fr_FR")
Faker.seed(42)
random.seed(42)

ENROLLMENT_DATE = datetime(2026, 9, 15)


# 1. Generation des etudiants

def generate_students():

    students = []

    for i in range(1, 81):

        student = {
            "student_id": f"STU{i:03d}",
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "email": f"stu{i:03d}@example.com",
            "group": f"G{((i - 1) // 20) + 1}",
            "enrollment_date": ENROLLMENT_DATE,
            "status": "active"
        }

        students.append(student)

    return students


# 2. Generation des modules et chapitres

def generate_courses():

    return [
        {
            "course_id": "CRS001",
            "title": "Fondamentaux NoSQL",
            "chapters": [
                {
                    "chapter_id": "CH01",
                    "title": "Introduction au NoSQL",
                    "order": 1
                },
                {
                    "chapter_id": "CH02",
                    "title": "Modelisation des donnees",
                    "order": 2
                },
                {
                    "chapter_id": "CH03",
                    "title": "Operations CRUD",
                    "order": 3
                }
            ]
        },
        {
            "course_id": "CRS002",
            "title": "MongoDB avance",
            "chapters": [
                {
                    "chapter_id": "CH04",
                    "title": "Requetes avancees",
                    "order": 1
                },
                {
                    "chapter_id": "CH05",
                    "title": "Indexation",
                    "order": 2
                },
                {
                    "chapter_id": "CH06",
                    "title": "Agregations MongoDB",
                    "order": 3
                }
            ]
        }
    ]


# 3. Generation des profils pedagogiques

def generate_profiles():

    profiles = (
        ["excellent"] * 16
        + ["average"] * 32
        + ["irregular"] * 16
        + ["struggling"] * 16
    )

    random.shuffle(profiles)

    return profiles


# 4. Generation des activites et evaluations

def generate_learning_data(students, courses):

    activities = []
    evaluations = []

    profiles = generate_profiles()

    progress_ranges = {
        "excellent": (85, 100),
        "average": (55, 100),
        "irregular": (20, 100),
        "struggling": (0, 60)
    }

    score_ranges = {
        "excellent": (14, 20),
        "average": (10, 15),
        "irregular": (5, 16),
        "struggling": (2, 10)
    }

    difficulty = {
        "CH01": 0,
        "CH02": 0.5,
        "CH03": 1,
        "CH04": 1.5,
        "CH05": 2,
        "CH06": 2.5
    }

    for student, profile in zip(students, profiles):

        for course in courses:

            for chapter in course["chapters"]:

                chapter_id = chapter["chapter_id"]

                # Progression
                low, high = progress_ranges[profile]
                progress = random.randint(low, high)

                if progress == 100:
                    status = "completed"
                elif progress == 0:
                    status = "not_started"
                else:
                    status = "in_progress"

                # Temps de travail et tentatives
                if progress == 0:
                    time_spent = 0
                    attempts = 0
                else:
                    time_spent = max(
                        5,
                        int(progress * random.uniform(0.6, 1.5))
                    )
                    attempts = random.randint(1, 5)

                activity = {
                    "student_id": student["student_id"],
                    "course_id": course["course_id"],
                    "chapter_id": chapter_id,
                    "progress": progress,
                    "time_spent_minutes": time_spent,
                    "attempts": attempts,
                    "status": status
                }

                activities.append(activity)

                # Calcul de la note
                low_score, high_score = score_ranges[profile]

                score = random.uniform(low_score, high_score)

                score += (progress - 70) / 20
                score -= difficulty[chapter_id]

                score = round(max(0, min(20, score)), 2)

                # Date de l'evaluation
                chapter_number = int(chapter_id[2:])

                evaluation_date = (
                    ENROLLMENT_DATE
                    + timedelta(
                        days=chapter_number * 7
                        + random.randint(0, 5)
                    )
                )

                evaluation = {
                    "student_id": student["student_id"],
                    "course_id": course["course_id"],
                    "chapter_id": chapter_id,
                    "score": score,
                    "max_score": 20,
                    "evaluation_date": evaluation_date
                }

                evaluations.append(evaluation)

    return activities, evaluations


# 5. Insertion sans duplication

def insert_documents(collection, documents, key_fields):

    operations = []

    for document in documents:

        query = {
            field: document[field]
            for field in key_fields
        }

        operation = UpdateOne(
            query,
            {"$setOnInsert": document},
            upsert=True
        )

        operations.append(operation)

    if operations:

        result = collection.bulk_write(operations)

        print(
            f"{collection.name} : "
            f"{result.upserted_count} nouveaux documents, "
            f"{result.matched_count} documents existants."
        )


# 6. Programme principal

def seed_database():

    db.command("ping")

    required = {
        "students", "courses", "activities", "evaluations"
    }

    if not required.issubset(db.list_collection_names()):
        raise RuntimeError(
            "Executez d'abord python -m scripts.init_db"
        )

    print("Generation du dataset EduTrack...")

    students = generate_students()
    courses = generate_courses()

    activities, evaluations = generate_learning_data(
        students,
        courses
    )

    insert_documents(
        db.students,
        students,
        ["student_id"]
    )

    insert_documents(
        db.courses,
        courses,
        ["course_id"]
    )

    insert_documents(
        db.activities,
        activities,
        ["student_id", "chapter_id"]
    )

    insert_documents(
        db.evaluations,
        evaluations,
        ["student_id", "chapter_id"]
    )

    print("\nVerification des collections :")

    total = 0

    for name in [
        "students",
        "courses",
        "activities",
        "evaluations"
    ]:

        count = db[name].count_documents({})
        total += count

        print(f"{name} : {count} documents")

    print(f"\nTotal : {total} documents")
    print("Generation terminee avec succes.")


if __name__ == "__main__":
    seed_database()
