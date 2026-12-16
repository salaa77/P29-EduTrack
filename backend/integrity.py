from backend.database import db


# Coherence entre la progression et le statut
ACTIVITY_RULE = {
    "$expr": {
        "$eq": [
            "$status",
            {
                "$switch": {
                    "branches": [
                        {
                            "case": {"$eq": ["$progress", 0]},
                            "then": "not_started"
                        },
                        {
                            "case": {"$eq": ["$progress", 100]},
                            "then": "completed"
                        }
                    ],
                    "default": "in_progress"
                }
            }
        ]
    }
}


# Unicite des identifiants et des ordres des chapitres
COURSE_RULE = {
    "$expr": {
        "$and": [
            {
                "$eq": [
                    {"$size": "$chapters"},
                    {
                        "$size": {
                            "$setUnion": ["$chapters.chapter_id", []]
                        }
                    }
                ]
            },
            {
                "$eq": [
                    {"$size": "$chapters"},
                    {
                        "$size": {
                            "$setUnion": ["$chapters.order", []]
                        }
                    }
                ]
            }
        ]
    }
}


def audit_references():
    """Detecter les references invalides entre les collections."""

    students = set(db.students.distinct("student_id"))

    valid_chapters = {
        (course["course_id"], chapter["chapter_id"])
        for course in db.courses.find()
        for chapter in course["chapters"]
    }

    issues = []

    for collection in ["activities", "evaluations"]:

        for document in db[collection].find():

            if document["student_id"] not in students:
                issues.append({
                    "collection": collection,
                    "document_id": str(document["_id"]),
                    "error": "Etudiant inexistant"
                })

            chapter = (
                document["course_id"],
                document["chapter_id"]
            )

            if chapter not in valid_chapters:
                issues.append({
                    "collection": collection,
                    "document_id": str(document["_id"]),
                    "error": "Association module-chapitre invalide"
                })

    return issues


def audit_chapter_ids():
    """Detecter les identifiants de chapitres dupliques."""

    seen = set()
    duplicates = set()

    for course in db.courses.find():
        for chapter in course["chapters"]:

            chapter_id = chapter["chapter_id"]

            if chapter_id in seen:
                duplicates.add(chapter_id)

            seen.add(chapter_id)

    return sorted(duplicates)


def build_validators():
    """Combiner les schemas existants et les regles metier."""

    rules = {
        "activities": ACTIVITY_RULE,
        "courses": COURSE_RULE
    }

    validators = {}

    for name, rule in rules.items():

        current = db[name].options()["validator"]

        schema = current.get("$jsonSchema")

        if schema is None:
            for condition in current.get("$and", []):
                if "$jsonSchema" in condition:
                    schema = condition["$jsonSchema"]
                    break

        if schema is None:
            raise RuntimeError(
                f"Schema JSON introuvable : {name}"
            )

        validators[name] = {
            "$and": [
                {"$jsonSchema": schema},
                rule
            ]
        }

    return validators


def strengthen_validators():
    """Verifier les donnees avant de renforcer les validateurs."""

    validators = build_validators()

    # Verification avant toute modification
    for name, validator in validators.items():

        invalid_count = db[name].count_documents({
            "$nor": [validator]
        })

        if invalid_count > 0:
            raise RuntimeError(
                f"{name} : {invalid_count} documents invalides"
            )

    reference_issues = audit_references()

    if reference_issues:
        raise RuntimeError(
            f"References invalides : {reference_issues}"
        )

    duplicates = audit_chapter_ids()

    if duplicates:
        raise RuntimeError(
            f"Chapitres dupliques : {duplicates}"
        )

    # Application des nouvelles contraintes
    for name, validator in validators.items():

        db.command({
            "collMod": name,
            "validator": validator,
            "validationLevel": "strict",
            "validationAction": "error"
        })

        print(f"[OK] Validateur renforce : {name}")