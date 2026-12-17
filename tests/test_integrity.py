"""Audit des references et migration des contraintes MongoDB."""
from copy import deepcopy

import pytest
from pymongo.errors import WriteError

from backend import integrity
from scripts import init_db


def test_clean_references(analytics_db):
    assert integrity.audit_references() == []
    assert integrity.audit_chapter_ids() == []


@pytest.mark.parametrize("collection", ["activities", "evaluations"])
@pytest.mark.parametrize("field,value,message", [
    ("student_id", "UNKNOWN", "Etudiant inexistant"),
    ("course_id", "WRONG", "Association module-chapitre invalide"),
    ("chapter_id", "UNKNOWN", "Association module-chapitre invalide"),
])
def test_detect_invalid_reference(analytics_db, collection, field, value, message):
    record = analytics_db[collection].find_one({"student_id": "TEST001"})
    analytics_db[collection].update_one({"_id": record["_id"]}, {"$set": {field: value}})
    assert integrity.audit_references() == [{
        "collection": collection, "document_id": str(record["_id"]), "error": message,
    }]


def test_detect_global_chapter_duplicates(analytics_db):
    analytics_db.courses.drop_index("chapters.chapter_id_1")
    analytics_db.courses.insert_one({
        "course_id": "OTHER", "title": "Autre module",
        "chapters": [{"chapter_id": "TEST_CH01", "title": "Doublon", "order": 1}],
    })
    assert integrity.audit_chapter_ids() == ["TEST_CH01"]
    with pytest.raises(RuntimeError, match="Chapitres dupliques"):
        integrity.strengthen_validators()


def test_build_validators_idempotent(analytics_db):
    validators = integrity.build_validators()
    assert validators == {
        "activities": {"$and": [init_db.activity_schema, integrity.ACTIVITY_RULE]},
        "courses": {"$and": [init_db.course_schema, integrity.COURSE_RULE]},
    }
    integrity.strengthen_validators()
    assert integrity.build_validators() == validators


def test_migrate_legacy_json_schema(analytics_db):
    for name, schema in [("activities", init_db.activity_schema), ("courses", init_db.course_schema)]:
        analytics_db.command("collMod", name, validator=schema)
    integrity.strengthen_validators()
    for name, validator in integrity.build_validators().items():
        options = analytics_db[name].options()
        assert options["validator"] == validator
        assert options["validationLevel"] == "strict"
        assert options["validationAction"] == "error"
    # La nouvelle regle doit refuser un statut incoherent.
    with pytest.raises(WriteError) as exc:
        analytics_db.activities.update_one({"student_id": "TEST001"}, {"$set": {"status": "completed"}})
    assert exc.value.code == 121
    assert analytics_db.activities.count_documents({}) == 3


def test_migration_refuses_inconsistent_data(analytics_db):
    analytics_db.command("collMod", "activities", validator=init_db.activity_schema)
    analytics_db.activities.update_one({"student_id": "TEST001"}, {"$set": {"status": "completed"}})
    before = deepcopy(analytics_db.activities.options()["validator"])
    with pytest.raises(RuntimeError, match="documents invalides"):
        integrity.strengthen_validators()
    assert analytics_db.activities.options()["validator"] == before


def test_migration_refuses_orphans(analytics_db):
    analytics_db.students.delete_one({"student_id": "TEST001"})
    with pytest.raises(RuntimeError, match="References invalides"):
        integrity.strengthen_validators()


def test_missing_json_schema(analytics_db):
    analytics_db.command("collMod", "activities", validator={"progress": {"$exists": True}})
    with pytest.raises(RuntimeError, match="Schema JSON introuvable"):
        integrity.build_validators()
