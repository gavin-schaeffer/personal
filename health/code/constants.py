round_to = 5

# A rough reps-to-load model used for both estimating a max and suggesting loads.
one_rm_conversion_key = {
    1: 1.00,
    2: 0.97,
    3: 0.94,
    4: 0.92,
    5: 0.89,
    6: 0.86,
    7: 0.83,
    8: 0.81,
    9: 0.78,
    10: 0.75,
    11: 0.73,
    12: 0.71,
}


def percent_1rm_for_reps(reps_possible: int) -> float:
    if reps_possible < 1:
        raise ValueError("reps_possible must be positive")
    if reps_possible in one_rm_conversion_key:
        return one_rm_conversion_key[reps_possible]
    return 30 / (30 + reps_possible)


def _profile(sets, reps, rir):
    if len(sets) != len(reps) or len(sets) != len(rir):
        raise ValueError("Each prescription week needs sets, reps, and RIR.")
    return {
        "sets": sets,
        "reps": reps,
        "rir": rir,
        # Reference for callers of get_role_profile. Actual loading uses each week's RIR.
        "rep_to_pct_1rm": {count: percent_1rm_for_reps(count + 2) for count in reps},
    }


# Eight weeks. Weeks 4 and 8 use fewer work sets and more reps in reserve.
PROGRAM_PRESCRIPTIONS = {
    "hypertrophy": {
        "main": _profile(
            [3, 3, 4, 2, 3, 4, 4, 2],
            [10, 10, 8, 10, 10, 8, 8, 10],
            [3, 2, 2, 4, 2, 2, 2, 4],
        ),
        "main_aux": _profile(
            [2, 3, 3, 2, 3, 3, 3, 2],
            [12, 12, 10, 12, 12, 10, 10, 12],
            [3, 2, 2, 4, 2, 2, 2, 4],
        ),
        "aux": _profile(
            [2, 2, 3, 1, 2, 3, 3, 1],
            [15, 15, 12, 15, 15, 15, 12, 15],
            [3, 2, 2, 4, 2, 2, 1, 4],
        ),
    },
    "strength": {
        "main": _profile(
            [3, 3, 3, 2, 3, 3, 3, 2],
            [5, 4, 4, 5, 4, 3, 3, 5],
            [3, 3, 2, 4, 2, 2, 2, 4],
        ),
        "main_aux": _profile(
            [2, 3, 3, 2, 3, 3, 3, 2],
            [8, 8, 7, 8, 8, 7, 6, 8],
            [3, 3, 2, 4, 3, 2, 2, 4],
        ),
        "aux": _profile(
            [2, 2, 2, 1, 2, 2, 2, 1],
            [15, 12, 12, 15, 12, 12, 10, 15],
            [3, 3, 2, 4, 3, 2, 2, 4],
        ),
    },
    "balanced": {
        "main": _profile(
            [3, 3, 3, 2, 3, 3, 3, 2],
            [8, 8, 6, 8, 8, 6, 6, 8],
            [3, 2, 2, 4, 3, 2, 2, 4],
        ),
        "main_aux": _profile(
            [2, 3, 3, 2, 3, 3, 3, 2],
            [12, 10, 8, 12, 10, 10, 8, 12],
            [3, 3, 2, 4, 3, 2, 2, 4],
        ),
        "aux": _profile(
            [2, 2, 2, 1, 2, 2, 2, 1],
            [15, 15, 12, 15, 15, 12, 12, 15],
            [3, 2, 2, 4, 3, 2, 2, 4],
        ),
    },
    "cardio": {
        "main": _profile(
            [2, 3, 3, 2, 3, 3, 3, 2],
            [8, 8, 8, 8, 8, 8, 8, 8],
            [3, 3, 2, 4, 3, 3, 2, 4],
        ),
        "main_aux": _profile(
            [2, 2, 2, 1, 2, 2, 2, 1],
            [10, 10, 10, 10, 10, 10, 10, 10],
            [3, 3, 3, 4, 3, 3, 3, 4],
        ),
        "aux": _profile(
            [2, 2, 2, 1, 2, 2, 2, 1],
            [12, 12, 12, 12, 12, 12, 12, 12],
            [3, 3, 2, 4, 3, 3, 2, 4],
        ),
    },
}

ROLE_TO_PRESCRIPTION = {
    "main": "main",
    "auxiliary": "main_aux",
    "isolation": "aux",
}

REST_INTERVALS_SECONDS = {
    "main": 180,
    "main_aux": 120,
    "aux": 90,
}

TARGET_RIR_BY_GOAL = {
    goal: {role: profile["rir"] for role, profile in roles.items()}
    for goal, roles in PROGRAM_PRESCRIPTIONS.items()
}


def get_program_prescription(training_goal: str, exercise_role: str):
    training_goal = (training_goal or "hypertrophy").lower().strip()
    exercise_role = (exercise_role or "aux").lower().strip()

    role_key = ROLE_TO_PRESCRIPTION.get(exercise_role, exercise_role)

    if training_goal not in PROGRAM_PRESCRIPTIONS:
        raise ValueError(
            f"training_goal must be one of: {list(PROGRAM_PRESCRIPTIONS.keys())}"
        )

    if role_key not in PROGRAM_PRESCRIPTIONS[training_goal]:
        raise ValueError(
            f"role_key must be one of: {list(PROGRAM_PRESCRIPTIONS[training_goal].keys())}"
        )

    return PROGRAM_PRESCRIPTIONS[training_goal][role_key]
