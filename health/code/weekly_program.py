from exercises import EXERCISES


LIFT_DAY_TITLES = {
    2: ("Full Body A", "Full Body B"),
    3: ("Full Body A", "Full Body B", "Full Body C"),
    4: ("Lower A", "Upper A", "Lower B", "Upper B"),
    5: ("Upper", "Lower A", "Pull", "Push", "Lower B"),
}

CARDIO_LIFT_TITLES = {
    1: ("Full Body",),
    2: ("Full Body A", "Full Body B"),
    3: ("Push", "Pull", "Legs"),
}

# These are movement alternatives to consider if they are comfortable to perform.
EXERCISE_ALTERNATIVES = {
    "back_squat": ("leg_press", "split_squat"),
    "leg_press": ("split_squat",),
    "split_squat": ("leg_press",),
    "deadlift": ("rdl", "hamstring_curl"),
    "rdl": ("hamstring_curl",),
    "back_extensions": ("hamstring_curl",),
    "flat_press": ("incline_press",),
    "incline_press": ("flat_press",),
    "shoulder_press": ("incline_press",),
    "barbell_back_row": ("incline_bench_support_back_row", "machine_row", "seated_cable_row"),
    "incline_bench_support_back_row": ("machine_row", "seated_cable_row"),
    "machine_row": ("incline_bench_support_back_row", "seated_cable_row"),
    "seated_cable_row": ("incline_bench_support_back_row", "machine_row"),
    "pull_down": ("machine_row", "pullovers"),
    "tricep_pushdowns": ("skull_crushers",),
    "skull_crushers": ("tricep_pushdowns",),
}

_CATALOG_ROLES = {"main": "main", "auxiliary": "main_aux", "isolation": "aux"}
_ROLE_PRIORITY = {"aux": 0, "main_aux": 1, "main": 2}


def _lift(key, role=None, *, set_limit=None):
    exercise = dict(EXERCISES[key], key=key)
    exercise["prescription_role"] = role or _CATALOG_ROLES[exercise["role"]]
    if set_limit is not None:
        exercise["set_limit"] = set_limit
    return exercise


def _strength_programs():
    def lower_a():
        return [
            _lift("back_squat"),
            _lift("hamstring_curl"),
            _lift("leg_extension"),
            _lift("calf_raises"),
        ]

    def lower_b():
        return [
            _lift("deadlift", set_limit=2),
            _lift("back_squat", set_limit=2),
            _lift("hamstring_curl"),
            _lift("calf_raises"),
            _lift("back_extensions", set_limit=2),
        ]

    def upper_a():
        return [
            _lift("flat_press"),
            _lift("barbell_back_row", "main_aux"),
            _lift("lateral_raises"),
            _lift("tricep_pushdowns"),
        ]

    return {
        2: [
            [
                _lift("back_squat"),
                _lift("flat_press"),
                _lift("pull_down", "main_aux"),
                _lift("hamstring_curl"),
                _lift("lateral_raises"),
                _lift("calf_raises"),
                _lift("back_extensions", set_limit=2),
            ],
            [
                _lift("deadlift", set_limit=2),
                _lift("flat_press", set_limit=2),
                _lift("barbell_back_row", "main_aux"),
                _lift("back_squat", set_limit=2),
                _lift("barbell_curl"),
                _lift("tricep_pushdowns"),
            ],
        ],
        3: [
            [
                _lift("back_squat"),
                _lift("flat_press"),
                _lift("barbell_back_row", "main_aux"),
                _lift("hamstring_curl"),
                _lift("calf_raises"),
            ],
            [
                _lift("deadlift", set_limit=2),
                _lift("pull_down", "main_aux"),
                _lift("shoulder_press", "main_aux"),
                _lift("rear_delts"),
                _lift("barbell_curl"),
            ],
            [
                _lift("flat_press"),
                _lift("back_squat", set_limit=2),
                _lift("incline_bench_support_back_row"),
                _lift("leg_extension"),
                _lift("lateral_raises"),
                _lift("tricep_pushdowns"),
                _lift("back_extensions", set_limit=2),
            ],
        ],
        4: [
            lower_a(),
            [
                _lift("flat_press"),
                _lift("barbell_back_row", "main_aux"),
                _lift("pull_down", "main_aux"),
                _lift("lateral_raises"),
                _lift("tricep_pushdowns"),
            ],
            lower_b(),
            [
                _lift("flat_press"),
                _lift("pull_down", "main_aux"),
                _lift("shoulder_press", "main_aux"),
                _lift("incline_bench_support_back_row"),
                _lift("rear_delts"),
                _lift("barbell_curl"),
            ],
        ],
        5: [
            upper_a(),
            lower_a(),
            [
                _lift("pull_down", "main_aux"),
                _lift("incline_bench_support_back_row"),
                _lift("rear_delts"),
                _lift("barbell_curl"),
            ],
            [
                _lift("flat_press"),
                _lift("shoulder_press", "main_aux"),
                _lift("lateral_raises"),
                _lift("tricep_pushdowns"),
            ],
            lower_b(),
        ],
    }


def _cardio_programs():
    return {
        1: [[
            _lift("back_squat"),
            _lift("flat_press"),
            _lift("pull_down", "main_aux"),
            _lift("rdl", "main_aux", set_limit=2),
            _lift("lateral_raises"),
            _lift("calf_raises"),
        ]],
        2: [
            [
                _lift("back_squat"),
                _lift("flat_press"),
                _lift("barbell_back_row", "main_aux"),
                _lift("hamstring_curl"),
                _lift("lateral_raises"),
                _lift("calf_raises"),
            ],
            [
                _lift("pull_down"),
                _lift("rdl", "main_aux", set_limit=2),
                _lift("incline_press", "main_aux"),
                _lift("leg_extension"),
                _lift("rear_delts"),
                _lift("barbell_curl"),
                _lift("tricep_pushdowns"),
            ],
        ],
        3: [
            [
                _lift("flat_press"),
                _lift("incline_press", "main_aux"),
                _lift("shoulder_press", "main_aux", set_limit=2),
                _lift("lateral_raises"),
                _lift("tricep_pushdowns"),
            ],
            [
                _lift("pull_down"),
                _lift("barbell_back_row"),
                _lift("rear_delts"),
                _lift("barbell_curl"),
                _lift("back_extensions", set_limit=1),
            ],
            [
                _lift("back_squat"),
                _lift("rdl", "main_aux", set_limit=2),
                _lift("leg_extension"),
                _lift("hamstring_curl"),
                _lift("calf_raises"),
            ],
        ],
    }


_PROGRAMS = {"strength": _strength_programs(), "cardio": _cardio_programs()}


def normalize_program_goal(goal_input):
    goal = (goal_input or "").strip().lower()
    if goal in ("s", "strength", "strength training"):
        return "strength"
    if goal in ("c", "cardio", "running"):
        return "cardio"
    raise ValueError("Choose strength (S) or cardio (C).")


def normalize_rank(rank_input):
    rank = (rank_input or "").strip().lower()
    if rank in ("b", "beginner", "e", "easy"):
        return "beginner"
    if rank in ("m", "medium", "intermediate"):
        return "medium"
    if rank in ("a", "advanced"):
        return "advanced"
    raise ValueError("Choose beginner (B), medium (M), or advanced (A).")


def user_program(rank_input, lifting_frequency_input, training_goal_input="strength"):
    normalize_rank(rank_input)
    goal = normalize_program_goal(training_goal_input)
    layouts = _PROGRAMS[goal]
    if lifting_frequency_input not in layouts:
        available_days = ", ".join(str(day) for day in layouts)
        raise ValueError(f"Choose {available_days} lifting days for a {goal} plan.")
    return [[exercise.copy() for exercise in day] for day in layouts[lifting_frequency_input]]


def apply_exercise_changes(selected_program, changes):
    """Apply exercise-key swaps, easier loading, or skips to every occurrence."""
    planned = {exercise["key"]: exercise for day in selected_program for exercise in day}
    for original, replacement in changes.items():
        if original not in planned:
            raise ValueError(f"{original} is not in the plan.")
        if replacement is None or replacement == original:
            continue
        if replacement not in EXERCISE_ALTERNATIVES.get(original, ()):
            raise ValueError(f"Choose an available alternative for {planned[original]['name']}.")
        if replacement in changes:
            raise ValueError(f"{EXERCISES[replacement]['name']} is also marked for modification.")

    modified = {key for key in changes.values() if key is not None}
    existing_roles = {
        key: exercise["prescription_role"]
        for key, exercise in planned.items()
        if changes.get(key, key) == key
    }
    replacement_roles = {}
    updated_program = []

    for day in selected_program:
        updated_day = {}
        for exercise in day:
            original = exercise["key"]
            replacement = changes.get(original, original)
            if replacement is None:
                continue

            if replacement == original:
                updated = exercise.copy()
            else:
                default_role = _CATALOG_ROLES[EXERCISES[replacement]["role"]]
                if replacement == "rdl":
                    default_role = "main_aux"
                role = min(default_role, exercise["prescription_role"], key=_ROLE_PRIORITY.get)
                updated = _lift(replacement, role, set_limit=exercise.get("set_limit"))
                updated["replaces"] = exercise["name"]
                replacement_roles[replacement] = min(
                    role, replacement_roles.get(replacement, role), key=_ROLE_PRIORITY.get
                )

            if replacement in modified:
                updated["modified"] = True

            # A substitute already on this day needs one entry, with the stricter set cap.
            if replacement in updated_day:
                first = updated_day[replacement]
                if "set_limit" in updated:
                    first["set_limit"] = min(updated["set_limit"], first.get("set_limit", updated["set_limit"]))
                if "replaces" in updated:
                    origins = (first.get("replaces"), updated["replaces"])
                    first["replaces"] = ", ".join(dict.fromkeys(name for name in origins if name))
            else:
                updated_day[replacement] = updated

        updated_program.append(list(updated_day.values()))

    # Use the existing tier of a shared alternate for a consistent weight across days.
    for day in updated_program:
        for exercise in day:
            key = exercise["key"]
            exercise["prescription_role"] = existing_roles.get(key) or replacement_roles[key]

    return updated_program
