TAPER_WEEK = 8
BENCHMARK_WEEK = 9

BUILD_REPS_BY_ROLE = {
    "main": (6, 6, 5, 5, 4, 4, 3),
    "main_aux": (10, 10, 9, 9, 8, 8, 7),
    "aux": (15, 15, 14, 14, 13, 12, 11),
}

# Percentages of the estimated max. The same build applies to both training goals.
BUILD_PERCENTAGES_BY_RANK = {
    "beginner": {
        "main": (72, 74, 76, 78, 80, 82, 84),
        "main_aux": (62, 63, 65, 66, 68, 69, 71),
        "aux": (53, 54, 55, 56, 58, 59, 60),
    },
    "medium": {
        "main": (75, 77, 79, 81, 83, 85, 87),
        "main_aux": (64, 65, 67, 68, 70, 71, 73),
        "aux": (55, 56, 57, 58, 60, 61, 62),
    },
    "advanced": {
        "main": (78, 79, 81, 83, 85, 86, 88),
        "main_aux": (66, 67, 69, 70, 72, 73, 75),
        "aux": (57, 58, 59, 61, 62, 63, 65),
    },
}

WORK_SETS_BY_RANK = {
    "beginner": {"main": 2, "main_aux": 2, "aux": 2},
    "medium": {"main": 3, "main_aux": 2, "aux": 2},
    "advanced": {"main": 3, "main_aux": 3, "aux": 2},
}

REST_INTERVALS_SECONDS = {"main": 240, "main_aux": 120, "aux": 90}
DEFAULT_LOAD_INCREMENTS = {"main": 5, "main_aux": 5, "aux": 2.5}
ROLE_TO_PRESCRIPTION = {"auxiliary": "main_aux", "isolation": "aux"}
