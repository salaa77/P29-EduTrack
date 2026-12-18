"""Authentification par cookie opaque, sans jeton accessible à JavaScript."""
import os
import secrets
from datetime import datetime, timedelta, timezone
from hashlib import sha256

from argon2 import PasswordHasher, Type
from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field, SecretStr
from pymongo import ReturnDocument

from backend import analytics, crud
from backend.database import db

COOKIE = "edutrack_session"
LIFETIME = 8 * 3600
ORIGINS = set(os.getenv(
    "EDUTRACK_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
).split(","))
hasher = PasswordHasher(type=Type.ID)
DUMMY_HASH = hasher.hash(secrets.token_urlsafe(32))


def digest(value):
    return sha256(value.encode()).hexdigest()


def check_csrf(request: Request):
    if request.method in {"GET", "HEAD", "OPTIONS"}:
        return
    if (request.headers.get("origin") not in ORIGINS
            or request.headers.get("x-edutrack") != "1"):
        raise HTTPException(403, "Origine ou en-tête de sécurité invalide.")


router = APIRouter(prefix="/auth", dependencies=[Depends(check_csrf)])


class Credentials(BaseModel):
    email: str = Field(max_length=254)
    password: SecretStr = Field(min_length=1, max_length=1024)


def enabled(user):
    if not user or not user["active"]:
        return False
    if user["role"] == "teacher":
        return True
    return db.students.find_one({
        "_id": user["student_ref"], "student_id": user["student_id"],
        "status": "active",
    }, {"_id": 1}) is not None


def current_user(request: Request):
    token = request.cookies.get(COOKIE)
    if not token:
        raise HTTPException(401, "Connexion requise.")
    session = db.sessions.find_one({
        "_id": digest(token), "expires_at": {"$gt": datetime.now(timezone.utc)}
    })
    user = session and db.users.find_one({"_id": session["user_id"]})
    if not enabled(user):
        db.sessions.delete_one({"_id": digest(token)})
        raise HTTPException(401, "Session invalide ou expirée.")
    return user


def teacher(user=Depends(current_user)):
    if user["role"] != "teacher":
        raise HTTPException(403, "Accès réservé aux enseignants.")


def public_user(user):
    return {"email": user["email"], "role": user["role"]}


def limit_attempts(request, email, now):
    # Compteurs atomiques par fenêtre de cinq minutes, partagés entre workers.
    ip = request.client.host if request.client else "unknown"
    for key, maximum in [(ip, 40), (ip + ":" + email, 8)]:
        bucket = digest(key) + ":" + str(int(now.timestamp()) // 300)
        item = db.login_attempts.find_one_and_update(
            {"_id": bucket},
            {"$inc": {"count": 1}, "$setOnInsert": {
                "expires_at": now + timedelta(minutes=5)
            }},
            upsert=True, return_document=ReturnDocument.AFTER,
        )
        if item["count"] > maximum:
            raise HTTPException(429, "Trop de tentatives. Réessayez dans cinq minutes.")


@router.post("/login")
def login(body: Credentials, request: Request, response: Response):
    email = body.email.strip().lower()
    now = datetime.now(timezone.utc)
    limit_attempts(request, email, now)
    user = db.users.find_one({"email": email})
    try:
        valid = hasher.verify(
            user["password_hash"] if user else DUMMY_HASH,
            body.password.get_secret_value(),
        )
    except VerifyMismatchError:
        valid = False
    if not valid or not enabled(user):
        raise HTTPException(401, "Identifiants invalides.")
    old = request.cookies.get(COOKIE)
    if old:
        db.sessions.delete_one({"_id": digest(old)})
    token = secrets.token_urlsafe(32)
    db.sessions.insert_one({
        "_id": digest(token), "user_id": user["_id"],
        "expires_at": now + timedelta(seconds=LIFETIME),
    })
    response.set_cookie(
        COOKIE, token, httponly=True, samesite="strict", max_age=LIFETIME,
        secure=request.url.scheme == "https" or request.headers["origin"].startswith("https://"),
    )
    return public_user(user)


@router.post("/logout")
def logout(request: Request, response: Response):
    token = request.cookies.get(COOKIE)
    if token:
        db.sessions.delete_one({"_id": digest(token)})
    response.delete_cookie(COOKIE, httponly=True, samesite="strict")
    return {"ok": True}


@router.get("/me")
def me(user=Depends(current_user)):
    return public_user(user)


@router.get("/me/dashboard")
def dashboard(user=Depends(current_user)):
    if user["role"] != "student":
        raise HTTPException(403, "Accès réservé aux étudiants.")
    sid = user["student_id"]
    return {
        "profile": analytics.get_student_progress(sid),
        "activities": analytics.get_student_chapters(sid),
        "evaluations": analytics.get_evaluation_history(sid),
        "courses": crud.get_courses(),
    }
