from pprint import pprint

from backend.advanced_analytics import (
    get_score_distribution,
    get_course_performance,
    get_engagement_statistics,
    get_monthly_performance,
    get_student_risk_analysis,
    get_evaluation_profile
)


def main():

    queries = [
        ("Q10 - Distribution des notes",
         get_score_distribution),

        ("Q11 - Performance par module",
         get_course_performance),

        ("Q12 - Engagement pedagogique",
         get_engagement_statistics),

        ("Q13 - Evolution mensuelle",
         get_monthly_performance),

        ("Q14 - Risque pedagogique",
         get_student_risk_analysis),

        ("Q15 - Profil des evaluations",
         get_evaluation_profile)
    ]

    for title, function in queries:

        print("\n" + "=" * 60)
        print(title)
        print("=" * 60)

        result = function()

        if function == get_student_risk_analysis:

            pprint(result[:5])

            print(
                "Total etudiants analyses :",
                len(result)
            )

            for level in [
                "high",
                "moderate",
                "low",
                "insufficient_data"
            ]:
                count = sum(
                    student["risk_level"] == level
                    for student in result
                )

                print(f"{level} : {count}")

        else:
            pprint(result)

    print("\nToutes les analyses ont ete executees.")


if __name__ == "__main__":
    main()