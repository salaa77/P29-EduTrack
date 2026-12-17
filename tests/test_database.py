"""Test de la configuration et du diagnostic, sans arreter MongoDB."""
from pathlib import Path
from unittest.mock import MagicMock
import runpy

import pytest
from pymongo.errors import ConnectionFailure

from backend import database


def test_configuration():
    assert database.db.name == database.MONGO_DB
    assert database.db.client is database.client


@pytest.mark.parametrize("failure", [False, True])
def test_connection_diagnostic(monkeypatch, capsys, failure):
    # Executer le vrai script, mais simuler uniquement le client reseau.
    fake_client = MagicMock()
    fake_client.__getitem__.return_value.name = "edutrack_test_diagnostic"
    if failure:
        fake_client.admin.command.side_effect = ConnectionFailure("simulated")
    factory = MagicMock(return_value=fake_client)
    monkeypatch.setattr("pymongo.MongoClient", factory)
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: None)
    monkeypatch.setenv("MONGO_URI", "mongodb://localhost:27017")
    monkeypatch.setenv("MONGO_DB", "edutrack_test_diagnostic")
    runpy.run_path(str(Path(database.__file__)), run_name="__main__")
    factory.assert_called_once_with("mongodb://localhost:27017", serverSelectionTimeoutMS=5000)
    fake_client.admin.command.assert_called_once_with("ping")
    output = capsys.readouterr().out
    if failure:
        assert "Erreur de connexion" in output
    else:
        assert "Connexion MongoDB reussie" in output
        assert "edutrack_test_diagnostic" in output
