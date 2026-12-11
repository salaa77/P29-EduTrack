
from backend.database import db


# 1. Indicateurs generaux du dashboard

def get_overview():

    evaluation_stats = list(db.evaluations.aggregate([
        {
            "$group": {
                "_id": None,
                "average_score": {"$avg": "$score"},
                "total": {"$sum": 1},
                "passed": {
                    "$sum": {
                        "$cond": [
                            {"$gte": ["$score", 10]},
                            1,
                            0
                        ]
                    }
                }
            }
        }
    ]))

    activity_stats = list(db.activities.aggregate([
        {
            "$group": {
                "_id": None,
                "average_progress": {"$avg": "$progress"},
                "completed": {
                    "$sum": {
                        "$cond": [
                            {"$eq": ["$status", "completed"]},
                            1,
                            0
                        ]
                    }
                }
            }
        }
    ]))

    e = evaluation_stats[0] if evaluation_stats else {}
    a = activity_stats[0] if activity_stats else {}

    total = e.get("total", 0)

    pass_rate = (
        e.get("passed", 0) / total * 100
        if total else 0
    )

    return {
        "total_students": db.students.count_documents({}),
        "total_courses": db.courses.count_documents({}),
        "total_activities": db.activities.count_documents({}),
        "total_evaluations": total,
        "average_score": round(e.get("average_score", 0), 2),
        "average_progress": round(a.get("average_progress", 0), 2),
        "pass_rate": round(pass_rate, 2),
        "completed_activities": a.get("completed", 0)
    }


# 2. Suivi individuel d'un etudiant

def get_student_progress(student_id):

    student = db.students.find_one(
        {"student_id": student_id},
        {"_id": 0}
    )

    if not student:
        return None

    progress = list(db.activities.aggregate([
        {
            "$match": {
                "student_id": student_id
            }
        },
        {
            "$group": {
                "_id": None,
                "average_progress": {"$avg": "$progress"},
                "total_time": {"$sum": "$time_spent_minutes"},
                "total_attempts": {"$sum": "$attempts"},
                "completed_chapters": {
                    "$sum": {
                        "$cond": [
                            {"$eq": ["$status", "completed"]},
                            1,
                            0
                        ]
                    }
                }
            }
        },
        {"$project": {"_id": 0}}
    ]))

    scores = list(db.evaluations.aggregate([
        {
            "$match": {
                "student_id": student_id
            }
        },
        {
            "$group": {
                "_id": None,
                "average_score": {"$avg": "$score"},
                "best_score": {"$max": "$score"},
                "lowest_score": {"$min": "$score"}
            }
        },
        {"$project": {"_id": 0}}
    ]))

    return {
        "student": student,
        "progress": progress[0] if progress else {},
        "scores": scores[0] if scores else {}
    }


# 3. Statistiques par groupe

def get_group_statistics():

    pipeline = [
        {
            "$lookup": {
                "from": "students",
                "localField": "student_id",
                "foreignField": "student_id",
                "as": "student"
            }
        },
        {"$unwind": "$student"},
        {
            "$group": {
                "_id": "$student.group",
                "average_score": {"$avg": "$score"},
                "total_evaluations": {"$sum": 1},
                "students": {"$addToSet": "$student_id"},
                "passed": {
                    "$sum": {
                        "$cond": [
                            {"$gte": ["$score", 10]},
                            1,
                            0
                        ]
                    }
                }
            }
        },
        {
            "$project": {
                "_id": 0,
                "group": "$_id",
                "student_count": {"$size": "$students"},
                "average_score": {
                    "$round": ["$average_score", 2]
                },
                "total_evaluations": 1,
                "pass_rate": {
                    "$round": [
                        {
                            "$multiply": [
                                {
                                    "$divide": [
                                        "$passed",
                                        "$total_evaluations"
                                    ]
                                },
                                100
                            ]
                        },
                        2
                    ]
                }
            }
        },
        {"$sort": {"average_score": -1}}
    ]

    return list(db.evaluations.aggregate(pipeline))


# 4. Indicateurs individuels de tous les etudiants

def student_metrics_pipeline():

    return [
        {
            "$lookup": {
                "from": "evaluations",
                "localField": "student_id",
                "foreignField": "student_id",
                "as": "evaluations"
            }
        },
        {
            "$lookup": {
                "from": "activities",
                "localField": "student_id",
                "foreignField": "student_id",
                "as": "activities"
            }
        },
        {
            "$project": {
                "_id": 0,
                "student_id": 1,
                "first_name": 1,
                "last_name": 1,
                "group": 1,
                "average_score": {
                    "$avg": "$evaluations.score"
                },
                "average_progress": {
                    "$avg": "$activities.progress"
                },
                "evaluation_count": {
                    "$size": "$evaluations"
                },
                "activity_count": {
                    "$size": "$activities"
                }
            }
        }
    ]


# 5. Identification des etudiants en difficulte

def get_at_risk_students(
    score_threshold=10,
    progress_threshold=50
):

    pipeline = student_metrics_pipeline()

    pipeline.extend([
        {
            "$match": {
                "$or": [
                    {
                        "evaluation_count": {"$gt": 0},
                        "average_score": {
                            "$lt": score_threshold
                        }
                    },
                    {
                        "activity_count": {"$gt": 0},
                        "average_progress": {
                            "$lt": progress_threshold
                        }
                    }
                ]
            }
        },
        {
            "$sort": {
                "average_score": 1,
                "average_progress": 1
            }
        }
    ])

    return list(db.students.aggregate(pipeline))


# 6. Classement des meilleurs etudiants

def get_top_students(limit=10):

    pipeline = student_metrics_pipeline()

    pipeline.extend([
        {
            "$match": {
                "evaluation_count": {"$gt": 0}
            }
        },
        {
            "$sort": {
                "average_score": -1,
                "average_progress": -1,
                "student_id": 1
            }
        },
        {"$limit": limit}
    ])

    return list(db.students.aggregate(pipeline))


# 7. Analyse des chapitres

def get_chapter_statistics():

    pipeline = [
        {"$unwind": "$chapters"},
        {
            "$lookup": {
                "from": "evaluations",
                "localField": "chapters.chapter_id",
                "foreignField": "chapter_id",
                "as": "evaluations"
            }
        },
        {
            "$lookup": {
                "from": "activities",
                "localField": "chapters.chapter_id",
                "foreignField": "chapter_id",
                "as": "activities"
            }
        },
        {
            "$project": {
                "_id": 0,
                "course_id": 1,
                "course_title": "$title",
                "chapter_id": "$chapters.chapter_id",
                "chapter_title": "$chapters.title",
                "average_score": {
                    "$round": [
                        {"$avg": "$evaluations.score"},
                        2
                    ]
                },
                "average_progress": {
                    "$round": [
                        {"$avg": "$activities.progress"},
                        2
                    ]
                },
                "evaluation_count": {
                    "$size": "$evaluations"
                }
            }
        },
        {"$sort": {"average_score": 1}}
    ]

    return list(db.courses.aggregate(pipeline))


# 8. Historique des evaluations

def get_evaluation_history(student_id):

    return list(
        db.evaluations.find(
            {"student_id": student_id},
            {"_id": 0}
        ).sort("evaluation_date", 1)
    )


# 9. Distribution des activites par statut

def get_activity_distribution():

    pipeline = [
        {
            "$group": {
                "_id": "$status",
                "count": {"$sum": 1}
            }
        },
        {
            "$project": {
                "_id": 0,
                "status": "$_id",
                "count": 1
            }
        },
        {"$sort": {"count": -1}}
    ]

    return list(db.activities.aggregate(pipeline))


# 10. Progression detaillee par chapitre

def get_student_chapters(student_id):

    pipeline = [
        {
            "$match": {
                "student_id": student_id
            }
        },
        {
            "$lookup": {
                "from": "courses",
                "localField": "course_id",
                "foreignField": "course_id",
                "as": "course"
            }
        },
        {"$unwind": "$course"},
        {"$unwind": "$course.chapters"},
        {
            "$match": {
                "$expr": {
                    "$eq": [
                        "$chapter_id",
                        "$course.chapters.chapter_id"
                    ]
                }
            }
        },
        {
            "$project": {
                "_id": 0,
                "chapter_id": 1,
                "chapter_title": "$course.chapters.title",
                "course_title": "$course.title",
                "progress": 1,
                "time_spent_minutes": 1,
                "attempts": 1,
                "status": 1
            }
        },
        {"$sort": {"chapter_id": 1}}
    ]

    return list(db.activities.aggregate(pipeline))
