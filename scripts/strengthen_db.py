from pprint import pprint

from backend.database import db
from backend.integrity import (
    audit_references,
    audit_chapter_ids,
    strengthen_validators
)


def main():

    print("=" * 60)
    print("EDUTRACK - AUDIT D'INTEGRITE MONGODB")
    print("=" * 60)

    db.command("ping")

    print("\n1. Verification des collections")

    for name in sorted(db.list_collection_names()):
        count = db[name].count_documents({})
        print(f"{name} : {count} documents")

    print("\n2. Verification des references")

    issues = audit_references()

    if issues:
        pprint(issues)
        raise RuntimeError("References invalides detectees")

    print("[OK] Aucune reference invalide")

    print("\n3. Verification des chapitres")

    duplicates = audit_chapter_ids()

    if duplicates:
        pprint(duplicates)
        raise RuntimeError("Chapitres dupliques")

    print("[OK] Identifiants des chapitres uniques")

    print("\n4. Renforcement des validateurs")

    strengthen_validators()

    print("\nAudit et migration termines avec succes.")


if __name__ == "__main__":
    main()