
from typing import Literal

from backend.routers.analytics import router as advanced_analytics_router

from fastapi.middleware.cors import CORSMiddleware

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse

import logging

from pymongo.errors import (
    DuplicateKeyError,
    PyMongoError,
    WriteError
)

logger = logging.getLogger("edutrack")

from backend.database import db
from backend import crud, analytics

from backend.schemas import (
    StudentCreate,
    StudentUpdate,
    ActivityUpdate,
    EvaluationUpdate
)


app = FastAPI(
    title="EduTrack API",
    description="API de suivi et d'analyse de la progression des etudiants",
    version="1.0.0"
)

app.include_router(advanced_analytics_router)
# Configuration CORS pour le frontend React

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ==============================================
# 1. GESTION DES ERREURS
# ==============================================

@app.exception_handler(DuplicateKeyError)
async def duplicate_error(request: Request, exc: DuplicateKeyError):

    return JSONResponse(
        status_code=409,
        content={
            "detail": "Identifiant ou email deja utilise."
        }
    )


@app.exception_handler(WriteError)
async def write_error(request: Request, exc: WriteError):

    if exc.code == 121:

        return JSONResponse(
            status_code=422,
            content={
                "detail": "Document non conforme aux contraintes MongoDB."
            }
        )

    logger.error(
        "Erreur MongoDB sur %s",
        request.url.path,
        exc_info=exc
    )

    return JSONResponse(
        status_code=503,
        content={
            "detail": "Erreur lors de l'ecriture en base."
        }
    )


@app.exception_handler(PyMongoError)
async def database_error(request: Request, exc: PyMongoError):

    logger.error(
        "Erreur MongoDB sur %s",
        request.url.path,
        exc_info=exc
    )

    return JSONResponse(
        status_code=503,
        content={
            "detail": "Erreur lors de l'acces a MongoDB."
        }
    )


# ==============================================
# 2. ROUTES GENERALES
# ==============================================

@app.get("/", tags=["Systeme"])
def home():

    return {
        "application": "EduTrack",
        "version": "1.0.0",
        "documentation": "/docs"
    }


@app.get("/health", tags=["Systeme"])
def health():

    db.command("ping")

    return {
        "status": "ok",
        "database": "connected"
    }


# ==============================================
# 3. GESTION DES ETUDIANTS
# ==============================================

@app.get("/students", tags=["Etudiants"])
def list_students(
    group: Literal["G1", "G2", "G3", "G4"] | None = None,
    status: Literal["active", "inactive"] | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200)
):

    return crud.get_students(
        group=group,
        status=status,
        skip=skip,
        limit=limit
    )


@app.get("/students/{student_id}", tags=["Etudiants"])
def read_student(student_id: str):

    student = crud.get_student(student_id)

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Etudiant introuvable."
        )

    return student


@app.post("/students", status_code=201, tags=["Etudiants"])
def add_student(student: StudentCreate):

    return crud.create_student(student.model_dump())


@app.put("/students/{student_id}", tags=["Etudiants"])
def edit_student(student_id: str, student: StudentUpdate):

    result = crud.update_student(
        student_id,
        student.model_dump()
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Etudiant introuvable."
        )

    return result


@app.delete("/students/{student_id}", tags=["Etudiants"])
def remove_student(student_id: str):

    if not crud.delete_student(student_id):
        raise HTTPException(
            status_code=404,
            detail="Etudiant introuvable."
        )

    return {
        "message": "Etudiant supprime.",
        "student_id": student_id
    }


# ==============================================
# 4. GESTION DES MODULES
# ==============================================

@app.get("/courses", tags=["Modules"])
def list_courses():

    return crud.get_courses()


# ==============================================
# 5. GESTION DES ACTIVITES
# ==============================================

@app.put(
    "/activities/{student_id}/{chapter_id}",
    tags=["Activites"]
)
def edit_activity(
    student_id: str,
    chapter_id: str,
    activity: ActivityUpdate
):

    data = activity.model_dump()

    if data["progress"] == 0 and (
        data["time_spent_minutes"] > 0
        or data["attempts"] > 0
    ):
        raise HTTPException(
            status_code=422,
            detail="Activite non commencee incoherente."
        )

    result = crud.update_activity(
        student_id,
        chapter_id,
        data
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Etudiant ou chapitre introuvable."
        )

    return result


# ==============================================
# 6. GESTION DES EVALUATIONS
# ==============================================

@app.put(
    "/evaluations/{student_id}/{chapter_id}",
    tags=["Evaluations"]
)
def edit_evaluation(
    student_id: str,
    chapter_id: str,
    evaluation: EvaluationUpdate
):

    result = crud.update_evaluation(
        student_id,
        chapter_id,
        evaluation.score
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Etudiant ou chapitre introuvable."
        )

    return result


# ==============================================
# 7. STATISTIQUES GENERALES
# ==============================================

@app.get("/analytics/overview", tags=["Statistiques"])
def overview():

    return analytics.get_overview()


@app.get("/analytics/groups", tags=["Statistiques"])
def groups():

    return analytics.get_group_statistics()


@app.get("/analytics/chapters", tags=["Statistiques"])
def chapters():

    return analytics.get_chapter_statistics()


@app.get("/analytics/at-risk", tags=["Statistiques"])
def at_risk(
    score_threshold: float = Query(10, ge=0, le=20),
    progress_threshold: float = Query(50, ge=0, le=100)
):

    return analytics.get_at_risk_students(
        score_threshold,
        progress_threshold
    )


@app.get("/analytics/top-students", tags=["Statistiques"])
def top_students(
    limit: int = Query(10, ge=1, le=100)
):

    return analytics.get_top_students(limit)


@app.get(
    "/analytics/activity-distribution",
    tags=["Statistiques"]
)
def activity_distribution():

    return analytics.get_activity_distribution()


# ==============================================
# 8. SUIVI INDIVIDUEL
# ==============================================

@app.get(
    "/analytics/students/{student_id}",
    tags=["Suivi individuel"]
)
def student_progress(student_id: str):

    if not crud.get_student(student_id):
        raise HTTPException(
            status_code=404,
            detail="Etudiant introuvable."
        )

    return analytics.get_student_progress(student_id)


@app.get(
    "/analytics/students/{student_id}/chapters",
    tags=["Suivi individuel"]
)
def student_chapters(student_id: str):

    if not crud.get_student(student_id):
        raise HTTPException(
            status_code=404,
            detail="Etudiant introuvable."
        )

    return analytics.get_student_chapters(student_id)


@app.get(
    "/analytics/students/{student_id}/evaluations",
    tags=["Suivi individuel"]
)
def student_evaluations(student_id: str):

    if not crud.get_student(student_id):
        raise HTTPException(
            status_code=404,
            detail="Etudiant introuvable."
        )

    return analytics.get_evaluation_history(student_id)
