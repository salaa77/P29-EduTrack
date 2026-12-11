from pprint import pprint

from backend.analytics import (
    get_overview,
    get_student_progress,
    get_group_statistics,
    get_at_risk_students,
    get_top_students,
    get_chapter_statistics,
    get_evaluation_history,
    get_activity_distribution,
    get_student_chapters
)


def display(title, data):

    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

    pprint(data, sort_dicts=False)


def main():

    display(
        "1. Indicateurs generaux",
        get_overview()
    )

    display(
        "2. Suivi individuel STU001",
        get_student_progress("STU001")
    )

    display(
        "3. Statistiques par groupe",
        get_group_statistics()
    )

    at_risk = get_at_risk_students()

    display(
        "4. Etudiants en difficulte - extrait",
        at_risk[:5]
    )

    print(
        f"Nombre total d'etudiants en difficulte : "
        f"{len(at_risk)}"
    )

    display(
        "5. Top 5 des etudiants",
        get_top_students(5)
    )

    display(
        "6. Statistiques des chapitres",
        get_chapter_statistics()
    )

    display(
        "7. Historique des evaluations STU001",
        get_evaluation_history("STU001")
    )

    display(
        "8. Distribution des activites",
        get_activity_distribution()
    )

    display(
        "9. Progression detaillee STU001",
        get_student_chapters("STU001")
    )

    print("\nToutes les requetes ont ete executees.")


if __name__ == "__main__":
    main()