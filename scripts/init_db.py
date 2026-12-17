
from backend.database import db
from pymongo import ASCENDING
from backend.integrity import ACTIVITY_RULE, COURSE_RULE

# ==================================================
# 1. Validation de la collection students
# ==================================================

student_schema = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": [
            "student_id",
            "first_name",
            "last_name",
            "email",
            "group",
            "enrollment_date",
            "status"
        ],
        "properties": {
            "student_id": {"bsonType": "string"},
            "first_name": {"bsonType": "string"},
            "last_name": {"bsonType": "string"},
            "email": {"bsonType": "string"},
            "group": {
                "enum": ["G1", "G2", "G3", "G4"]
            },
            "enrollment_date": {"bsonType": "date"},
            "status": {
                "enum": ["active", "inactive"]
            }
        }
    }
}


# ==================================================
# 2. Validation de la collection courses
# ==================================================

course_schema = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": [
            "course_id",
            "title",
            "chapters"
        ],
        "properties": {
            "course_id": {"bsonType": "string"},
            "title": {"bsonType": "string"},
            "chapters": {
                "bsonType": "array",
                "minItems": 1,
                "items": {
                    "bsonType": "object",
                    "required": [
                        "chapter_id",
                        "title",
                        "order"
                    ],
                    "properties": {
                        "chapter_id": {
                            "bsonType": "string"
                        },
                        "title": {
                            "bsonType": "string"
                        },
                        "order": {
                            "bsonType": "int",
                            "minimum": 1
                        }
                    }
                }
            }
        }
    }
}


# ==================================================
# 3. Validation de la collection activities
# ==================================================

activity_schema = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": [
            "student_id",
            "course_id",
            "chapter_id",
            "progress",
            "time_spent_minutes",
            "attempts",
            "status"
        ],
        "properties": {
            "student_id": {"bsonType": "string"},
            "course_id": {"bsonType": "string"},
            "chapter_id": {"bsonType": "string"},
            "progress": {
                "bsonType": "int",
                "minimum": 0,
                "maximum": 100
            },
            "time_spent_minutes": {
                "bsonType": "int",
                "minimum": 0
            },
            "attempts": {
                "bsonType": "int",
                "minimum": 0
            },
            "status": {
                "enum": [
                    "not_started",
                    "in_progress",
                    "completed"
                ]
            }
        }
    }
}


# ==================================================
# 4. Validation de la collection evaluations
# ==================================================

evaluation_schema = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": [
            "student_id",
            "course_id",
            "chapter_id",
            "score",
            "max_score",
            "evaluation_date"
        ],
        "properties": {
            "student_id": {"bsonType": "string"},
            "course_id": {"bsonType": "string"},
            "chapter_id": {"bsonType": "string"},
            "score": {
                "bsonType": ["double", "int"],
                "minimum": 0,
                "maximum": 20
            },
            "max_score": {
                "bsonType": "int",
                "enum": [20]
            },
            "evaluation_date": {
                "bsonType": "date"
            }
        }
    }
}


# ==================================================
# 5. Creation des collections
# ==================================================

def create_collections():

    schemas = {
        "students": student_schema,
        "courses": course_schema,
        "activities": activity_schema,
        "evaluations": evaluation_schema
    }

    existing = db.list_collection_names()

    for name, schema in schemas.items():

        # Nouvelles regles d'integrite MongoDB
        if name == "activities":
            schema = {"$and": [schema, ACTIVITY_RULE]}

        elif name == "courses":
            schema = {"$and": [schema, COURSE_RULE]}

        if name not in existing:

            db.create_collection(
                name,
                validator=schema,
                validationLevel="strict",
                validationAction="error"
            )

            print(f"Collection {name} creee.")

        else:

            db.command({
                "collMod": name,
                "validator": schema,
                "validationLevel": "strict",
                "validationAction": "error"
            })

            print(f"Collection {name} mise a jour.")


# ==================================================
# 6. Creation des index
# ==================================================

def create_indexes():

    # Students
    db.students.create_index(
        "student_id",
        unique=True
    )

    db.students.create_index(
        "email",
        unique=True
    )

    db.students.create_index("group")

    # Courses
    db.courses.create_index(
        "course_id",
        unique=True
    )

    db.courses.create_index(
    "chapters.chapter_id",
    unique=True
)

    # Activities
    db.activities.create_index(
        [
            ("student_id", ASCENDING),
            ("chapter_id", ASCENDING)
        ],
        unique=True
    )

    db.activities.create_index("chapter_id")

    # Evaluations
    db.evaluations.create_index(
        [
            ("student_id", ASCENDING),
            ("chapter_id", ASCENDING)
        ],
        unique=True
    )

    db.evaluations.create_index("chapter_id")

    db.evaluations.create_index("score")

    print("Tous les index ont ete crees.")


# ==================================================
# 7. Programme principal
# ==================================================

if __name__ == "__main__":

    print("Initialisation de EduTrack...")

    db.command("ping")

    create_collections()

    create_indexes()

    print("Initialisation terminee avec succes.")
