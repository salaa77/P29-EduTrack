from backend.database import db


# Q10 - Distribution des notes
def get_score_distribution():

    pipeline = [
        {
            "$bucket": {
                "groupBy": "$score",
                "boundaries": [0, 5, 10, 12, 14, 16, 20.01],
                "default": "other",
                "output": {
                    "count": {"$sum": 1},
                    "average_score": {
                        "$avg": "$score"
                    }
                }
            }
        }
    ]

    return list(db.evaluations.aggregate(pipeline))


# Q11 - Performance par module
def get_course_performance():

    pipeline = [
        {
            "$group": {
                "_id": "$course_id",
                "average_score": {"$avg": "$score"},
                "total_evaluations": {"$sum": 1},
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
            "$lookup": {
                "from": "courses",
                "localField": "_id",
                "foreignField": "course_id",
                "as": "course"
            }
        },
        {"$unwind": "$course"},
        {
            "$project": {
                "_id": 0,
                "course_id": "$_id",
                "course_title": "$course.title",
                "total_evaluations": 1,
                "average_score": {
                    "$round": ["$average_score", 2]
                },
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


# Q12 - Engagement par chapitre
def get_engagement_statistics():

    pipeline = [
        {
            "$group": {
                "_id": {
                    "course_id": "$course_id",
                    "chapter_id": "$chapter_id"
                },
                "student_count": {"$sum": 1},
                "average_time": {
                    "$avg": "$time_spent_minutes"
                },
                "average_attempts": {
                    "$avg": "$attempts"
                },
                "average_progress": {
                    "$avg": "$progress"
                },
                "total_time": {
                    "$sum": "$time_spent_minutes"
                }
            }
        },
        {
            "$project": {
                "_id": 0,
                "course_id": "$_id.course_id",
                "chapter_id": "$_id.chapter_id",
                "student_count": 1,
                "total_time": 1,
                "average_time": {
                    "$round": ["$average_time", 2]
                },
                "average_attempts": {
                    "$round": ["$average_attempts", 2]
                },
                "average_progress": {
                    "$round": ["$average_progress", 2]
                }
            }
        },
        {"$sort": {"chapter_id": 1}}
    ]

    return list(db.activities.aggregate(pipeline))


# Q13 - Evolution mensuelle des notes
def get_monthly_performance():

    pipeline = [
        {
            "$group": {
                "_id": {
                    "$dateToString": {
                        "format": "%Y-%m",
                        "date": "$evaluation_date"
                    }
                },
                "average_score": {"$avg": "$score"},
                "evaluation_count": {"$sum": 1}
            }
        },
        {
            "$project": {
                "_id": 0,
                "month": "$_id",
                "average_score": {
                    "$round": ["$average_score", 2]
                },
                "evaluation_count": 1
            }
        },
        {"$sort": {"month": 1}}
    ]

    return list(db.evaluations.aggregate(pipeline))


# Q14 - Evaluation du risque pedagogique
def get_student_risk_analysis():

    pipeline = [
        {"$match": {"status": "active"}},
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
            "$addFields": {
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
        },
        {
            "$addFields": {
                "risk_score": {
                    "$cond": [
                        {
                            "$or": [
                                {"$eq": ["$evaluation_count", 0]},
                                {"$eq": ["$activity_count", 0]}
                            ]
                        },
                        None,
                        {
                            "$round": [
                                {
                                    "$add": [
                                        {
                                            "$multiply": [
                                                {
                                                    "$subtract": [
                                                        1,
                                                        {
                                                            "$divide": [
                                                                "$average_score",
                                                                20
                                                            ]
                                                        }
                                                    ]
                                                },
                                                60
                                            ]
                                        },
                                        {
                                            "$multiply": [
                                                {
                                                    "$subtract": [
                                                        1,
                                                        {
                                                            "$divide": [
                                                                "$average_progress",
                                                                100
                                                            ]
                                                        }
                                                    ]
                                                },
                                                40
                                            ]
                                        }
                                    ]
                                },
                                2
                            ]
                        }
                    ]
                }
            }
        },
        {
            "$addFields": {
                "risk_level": {
                    "$switch": {
                        "branches": [
                            {
                                "case": {
                                    "$eq": ["$risk_score", None]
                                },
                                "then": "insufficient_data"
                            },
                            {
                                "case": {
                                    "$gte": ["$risk_score", 60]
                                },
                                "then": "high"
                            },
                            {
                                "case": {
                                    "$gte": ["$risk_score", 35]
                                },
                                "then": "moderate"
                            }
                        ],
                        "default": "low"
                    }
                }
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
                    "$round": ["$average_score", 2]
                },
                "average_progress": {
                    "$round": ["$average_progress", 2]
                },
                "evaluation_count": 1,
                "activity_count": 1,
                "risk_score": 1,
                "risk_level": 1
            }
        },
        {"$sort": {"risk_score": -1, "student_id": 1}}
    ]

    return list(db.students.aggregate(pipeline))


# Q15 - Analyse multidimensionnelle des evaluations
def get_evaluation_profile():

    pipeline = [
        {
            "$facet": {
                "summary": [
                    {
                        "$group": {
                            "_id": None,
                            "count": {"$sum": 1},
                            "average": {"$avg": "$score"},
                            "minimum": {"$min": "$score"},
                            "maximum": {"$max": "$score"},
                            "standard_deviation": {
                                "$stdDevPop": "$score"
                            }
                        }
                    },
                    {"$project": {"_id": 0}}
                ],
                "distribution": [
                    {
                        "$bucket": {
                            "groupBy": "$score",
                            "boundaries": [0, 5, 10, 15, 20.01],
                            "default": "other",
                            "output": {
                                "count": {"$sum": 1}
                            }
                        }
                    }
                ],
                "success_failure": [
                    {
                        "$group": {
                            "_id": {
                                "$cond": [
                                    {"$gte": ["$score", 10]},
                                    "passed",
                                    "failed"
                                ]
                            },
                            "count": {"$sum": 1}
                        }
                    }
                ]
            }
        }
    ]

    return next(db.evaluations.aggregate(pipeline), {})