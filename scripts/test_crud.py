
from backend import crud
from backend.database import db


def main():

    student_id = "STU999"

    if crud.get_student(student_id):
        raise RuntimeError(
            "L'identifiant de test existe deja."
        )

    initial_count = db.students.count_documents({})

    student_data = {
        "student_id": student_id,
        "first_name": "Amine",
        "last_name": "Test",
        "email": "test.crud@example.com",
        "group": "G1",
        "status": "active"
    }

    created = False

    try:

        # Test CREATE
        student = crud.create_student(student_data)
        created = True

        assert student["student_id"] == student_id

        print("[OK] Creation de l'etudiant")

        # Test READ
        student = crud.get_student(student_id)

        assert student is not None

        print("[OK] Consultation de l'etudiant")

        # Test UPDATE
        student = crud.update_student(
            student_id,
            {"group": "G2"}
        )

        assert student["group"] == "G2"

        print("[OK] Modification du groupe")

        # Test ACTIVITE
        activity = crud.update_activity(
            student_id,
            "CH01",
            {
                "progress": 75,
                "time_spent_minutes": 60,
                "attempts": 2
            }
        )

        assert activity["progress"] == 75
        assert activity["status"] == "in_progress"

        print("[OK] Ajout d'une activite")

        # Test EVALUATION
        evaluation = crud.update_evaluation(
            student_id,
            "CH01",
            15.5
        )

        assert evaluation["score"] == 15.5

        print("[OK] Ajout d'une evaluation")

        # Test REFERENCE INVALIDE
        invalid = crud.update_evaluation(
            student_id,
            "CH99",
            12
        )

        assert invalid is None

        print("[OK] Refus d'un chapitre inexistant")

        # Test DELETE
        assert crud.delete_student(student_id)

        assert crud.get_student(student_id) is None

        assert db.activities.count_documents({
            "student_id": student_id
        }) == 0

        assert db.evaluations.count_documents({
            "student_id": student_id
        }) == 0

        print("[OK] Suppression en cascade")

    finally:

        # Nettoyage des donnees de test
        if created and crud.get_student(student_id):
            crud.delete_student(student_id)

    assert db.students.count_documents({}) == initial_count

    print("\nTous les tests CRUD sont valides.")
    print("Le dataset initial est conserve.")


if __name__ == "__main__":
    main()
