
from datetime import datetime, timezone

from backend.database import db


# ==============================================
# 1. GESTION DES ETUDIANTS
# ==============================================

# Afficher la liste des etudiants

def get_students(
    group=None,
    status=None,
    skip=0,
    limit=100
):

    query = {}

    if group:
        query["group"] = group

    if status:
        query["status"] = status

    return list(
        db.students.find(
            query,
            {"_id": 0}
        )
        .sort("student_id", 1)
        .skip(skip)
        .limit(limit)
    )


# Rechercher un etudiant par identifiant

def get_student(student_id):

    return db.students.find_one(
        {"student_id": student_id},
        {"_id": 0}
    )


# Ajouter un nouvel etudiant

def create_student(data):

    document = {
        **data,
        "enrollment_date": datetime.now(timezone.utc)
    }

    db.students.insert_one(document)

    return get_student(data["student_id"])


# Modifier les informations d'un etudiant

def update_student(student_id, data):

    result = db.students.update_one(
        {"student_id": student_id},
        {"$set": data}
    )

    if result.matched_count == 0:
        return None

    return get_student(student_id)


# Supprimer un etudiant

def delete_student(student_id):

    if not get_student(student_id):
        return False

    # Supprimer les activites associees
    db.activities.delete_many({
        "student_id": student_id
    })

    # Supprimer les evaluations associees
    db.evaluations.delete_many({
        "student_id": student_id
    })

    # Supprimer l'etudiant
    db.students.delete_one({
        "student_id": student_id
    })

    return True


# ==============================================
# 2. GESTION DES MODULES
# ==============================================

# Afficher les modules et leurs chapitres

def get_courses():

    return list(
        db.courses.find(
            {},
            {"_id": 0}
        ).sort("course_id", 1)
    )


# Rechercher le module contenant un chapitre

def get_chapter_course(chapter_id):

    return db.courses.find_one(
        {"chapters.chapter_id": chapter_id},
        {"_id": 0}
    )


# ==============================================
# 3. GESTION DES ACTIVITES
# ==============================================

def update_activity(student_id, chapter_id, data):

    course = get_chapter_course(chapter_id)

    # Verification des references
    if not get_student(student_id) or not course:
        return None

    progress = data["progress"]

    # Determination automatique du statut
    if progress == 100:
        status = "completed"

    elif progress == 0:
        status = "not_started"

    else:
        status = "in_progress"

    document = {
        "student_id": student_id,
        "course_id": course["course_id"],
        "chapter_id": chapter_id,
        "progress": progress,
        "time_spent_minutes": data["time_spent_minutes"],
        "attempts": data["attempts"],
        "status": status
    }

    db.activities.update_one(
        {
            "student_id": student_id,
            "chapter_id": chapter_id
        },
        {"$set": document},
        upsert=True
    )

    return db.activities.find_one(
        {
            "student_id": student_id,
            "chapter_id": chapter_id
        },
        {"_id": 0}
    )


# ==============================================
# 4. GESTION DES EVALUATIONS
# ==============================================

def update_evaluation(student_id, chapter_id, score):

    course = get_chapter_course(chapter_id)

    # Verification des references
    if not get_student(student_id) or not course:
        return None

    document = {
        "student_id": student_id,
        "course_id": course["course_id"],
        "chapter_id": chapter_id,
        "score": score,
        "max_score": 20,
        "evaluation_date": datetime.now(timezone.utc)
    }

    db.evaluations.update_one(
        {
            "student_id": student_id,
            "chapter_id": chapter_id
        },
        {"$set": document},
        upsert=True
    )

    return db.evaluations.find_one(
        {
            "student_id": student_id,
            "chapter_id": chapter_id
        },
        {"_id": 0}
    )
