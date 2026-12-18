"""Provisionnement interactif sans écrasement des comptes existants."""
import argparse
import re
import sys
from getpass import getpass

from backend.auth import hasher
from backend.database import db


def initialize(database):
    users = {
        "bsonType": "object",
        "required": ["email", "role", "active", "password_hash"],
        "additionalProperties": False,
        "properties": {
            "_id": {"bsonType": "objectId"},
            "email": {"bsonType": "string", "pattern": r"^[^@\s]+@[^@\s]+\.[^@\s]+$"},
            "password_hash": {"bsonType": "string", "pattern": r"^\$argon2id\$"},
            "role": {"enum": ["teacher", "student"]},
            "active": {"bsonType": "bool"},
            "student_id": {"bsonType": "string", "minLength": 1},
            "student_ref": {"bsonType": "objectId"},
        },
        "oneOf": [
            {"properties": {"role": {"enum": ["student"]}},
             "required": ["student_id", "student_ref"]},
            {"properties": {"role": {"enum": ["teacher"]}},
             "not": {"anyOf": [{"required": ["student_id"]}, {"required": ["student_ref"]}]}},
        ],
    }
    sessions = {
        "bsonType": "object", "required": ["_id", "user_id", "expires_at"],
        "additionalProperties": False,
        "properties": {
            "_id": {"bsonType": "string", "pattern": "^[a-f0-9]{64}$"},
            "user_id": {"bsonType": "objectId"},
            "expires_at": {"bsonType": "date"},
        },
    }
    for name, schema in [("users", users), ("sessions", sessions)]:
        validator = {"$jsonSchema": schema}
        if name in database.list_collection_names():
            database.command("collMod", name, validator=validator)
        else:
            database.create_collection(name, validator=validator)
    database.users.create_index("email", unique=True)
    database.users.create_index("student_ref", unique=True, sparse=True)
    database.sessions.create_index("expires_at", expireAfterSeconds=0)
    database.login_attempts.create_index("expires_at", expireAfterSeconds=0)


def provision(email, student=None):
    email = email.strip().lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) or len(email) > 254:
        raise SystemExit("Adresse e-mail invalide.")
    account = {"email": email, "active": True, "role": "teacher"}
    if student:
        account.update(role="student", student_id=student["student_id"],
                       student_ref=student["_id"])
    existing = db.users.find_one({"email": email})
    if existing:
        if existing["role"] != account["role"] or existing.get("student_ref") != account.get("student_ref"):
            raise SystemExit("Adresse déjà associée à un autre compte.")
        print(email, "déjà provisionné, inchangé.")
        return
    if student and db.users.find_one({"student_ref": student["_id"]}):
        print(student["student_id"], "déjà associé à un compte, inchangé.")
        return
    password = getpass(f"Mot de passe pour {email} (12 à 1024 caractères) : ")
    if not 12 <= len(password) <= 1024 or password != getpass("Confirmation : "):
        raise SystemExit("Longueur ou confirmation incorrecte.")
    db.users.insert_one({**account, "password_hash": hasher.hash(password)})
    print(email, "créé.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--teacher", required=True, help="Adresse e-mail de connexion")
    parser.add_argument("--students", nargs="*", default=["STU001", "STU002"])
    args = parser.parse_args()
    if not sys.stdin.isatty():
        raise SystemExit("Utilisez un terminal interactif.")
    initialize(db)
    provision(args.teacher)
    for sid in args.students:
        student = db.students.find_one({"student_id": sid, "status": "active"})
        if not student:
            raise SystemExit(f"{sid} absent ou inactif.")
        provision(student["email"], student)


if __name__ == "__main__":
    main()
