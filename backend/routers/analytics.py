from fastapi import APIRouter, HTTPException
from pymongo.errors import PyMongoError

from backend.advanced_analytics import (
    get_score_distribution,
    get_course_performance,
    get_engagement_statistics,
    get_monthly_performance,
    get_student_risk_analysis,
    get_evaluation_profile
)


router = APIRouter(
    prefix="/analytics/advanced",
    tags=["Advanced Analytics"]
)


def execute_query(function):
    """Executer une analyse avec gestion des erreurs MongoDB."""

    try:
        return function()

    except PyMongoError as exc:
        raise HTTPException(
            status_code=503,
            detail="Service analytique temporairement indisponible."
        ) from exc


@router.get("/score-distribution")
def score_distribution():
    return execute_query(get_score_distribution)


@router.get("/course-performance")
def course_performance():
    return execute_query(get_course_performance)


@router.get("/engagement")
def engagement():
    return execute_query(get_engagement_statistics)


@router.get("/monthly-performance")
def monthly_performance():
    return execute_query(get_monthly_performance)


@router.get("/student-risk")
def student_risk():
    return execute_query(get_student_risk_analysis)


@router.get("/evaluation-profile")
def evaluation_profile():
    return execute_query(get_evaluation_profile)