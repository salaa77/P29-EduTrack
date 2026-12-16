from uuid import uuid4

import pytest

from backend.database import client, db


@pytest.fixture(scope="session")
def test_db():
    """Creer une base temporaire isolee pour les tests."""

    database_name = f"edutrack_test_{uuid4().hex}"

    assert database_name != db.name
    assert database_name.startswith("edutrack_test_")

    database = client[database_name]

    try:
        for name in [
            "students",
            "courses",
            "activities",
            "evaluations"
        ]:
            options = db[name].options()

            database.create_collection(name, **options)

            for index in db[name].list_indexes():

                if index["name"] == "_id_":
                    continue

                database[name].create_index(
                    list(index["key"].items()),
                    name=index["name"],
                    unique=index.get("unique", False)
                )

        yield database

    finally:
        client.drop_database(database_name)