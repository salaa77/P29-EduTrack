from backend.database import db


def explain_query(collection, query, hint=None):

    command = {
        "find": collection,
        "filter": query
    }

    if hint is not None:
        command["hint"] = hint

    result = db.command(
        "explain",
        command,
        verbosity="executionStats"
    )

    stats = result["executionStats"]

    return {
        "returned": stats["nReturned"],
        "documents_examined": stats["totalDocsExamined"],
        "keys_examined": stats["totalKeysExamined"],
        "execution_time_ms": stats["executionTimeMillis"]
    }


def compare_indexes(title, collection, query, index):

    print("\n" + "=" * 65)
    print(title)
    print("=" * 65)

    without_index = explain_query(
        collection,
        query,
        {"$natural": 1}
    )

    with_index = explain_query(
        collection,
        query,
        index
    )

    automatic = explain_query(
        collection,
        query
    )

    print(f"{'Indicateur':25} {'Sans index':>12} "
          f"{'Avec index':>12} {'Auto':>10}")

    print("-" * 65)

    for key in without_index:

        print(
            f"{key:25} "
            f"{without_index[key]:>12} "
            f"{with_index[key]:>12} "
            f"{automatic[key]:>10}"
        )

    before = without_index["documents_examined"]
    after = with_index["documents_examined"]

    if before > 0:

        reduction = (1 - after / before) * 100

        print(
            f"\nReduction des documents examines : "
            f"{reduction:.2f}%"
        )

    assert (
        without_index["returned"]
        == with_index["returned"]
        == automatic["returned"]
    ), "Resultats incoherents"

    print("[OK] Resultats identiques en nombre")


def main():

    compare_indexes(
        "B01 - Recherche d'un etudiant",
        "students",
        {"student_id": "STU001"},
        "student_id_1"
    )

    compare_indexes(
        "B02 - Recherche par groupe",
        "students",
        {"group": "G1"},
        "group_1"
    )

    compare_indexes(
        "B03 - Recherche des activites d'un etudiant",
        "activities",
        {"student_id": "STU001"},
        "student_id_1_chapter_id_1"
    )

    compare_indexes(
        "B04 - Recherche d'une activite precise",
        "activities",
        {
            "student_id": "STU001",
            "chapter_id": "CH01"
        },
        "student_id_1_chapter_id_1"
    )

    compare_indexes(
        "B05 - Recherche des evaluations d'un chapitre",
        "evaluations",
        {"chapter_id": "CH06"},
        "chapter_id_1"
    )

    compare_indexes(
        "B06 - Recherche des notes insuffisantes",
        "evaluations",
        {"score": {"$lt": 10}},
        "score_1"
    )

    print("\nBenchmark termine avec succes.")


if __name__ == "__main__":
    main()