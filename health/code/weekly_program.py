from exercises import EXERCISES

E = EXERCISES

LIFT_DAY_TITLES = {
    2: ("Full Body A", "Full Body B"),
    3: ("Full Body A", "Full Body B", "Full Body C"),
    4: ("Lower A", "Upper A", "Lower B", "Upper B"),
    5: ("Upper", "Lower A", "Pull", "Push", "Lower B"),
}


def _lift(key, role=None, *, set_limit=None):
    exercise = dict(E[key], key=key)
    if role is not None:
        exercise["prescription_role"] = role
    if set_limit is not None:
        exercise["set_limit"] = set_limit
    return exercise


def _standard_program(goal, rank):
    strength = goal == "strength"
    advanced = rank == "advanced"
    squat = "back_squat" if advanced else "leg_press"
    second_squat = squat if strength else "split_squat"
    second_press = "flat_press" if strength else "incline_press"
    row = "barbell_back_row" if advanced else "incline_bench_support_back_row"
    other_row = "incline_bench_support_back_row" if advanced else "machine_row"
    pull_role = "main_aux" if strength else "main"

    def hinge():
        if strength and advanced:
            return _lift("deadlift", "main", set_limit=2)
        # In a strength plan, a beginner practices the hinge at moderate reps.
        return _lift("rdl", "main_aux" if strength else "main", set_limit=3)

    def lower_a():
        return [
            _lift(squat, "main"),
            _lift("hamstring_curl"),
            _lift("leg_extension"),
            _lift("calf_raises"),
        ]

    def lower_b():
        return [
            hinge(),
            _lift(second_squat, "main_aux"),
            _lift("hamstring_curl"),
            _lift("calf_raises"),
            _lift("back_extensions", set_limit=2),
        ]

    def upper_a():
        return [
            _lift("flat_press", "main"),
            _lift(row, pull_role),
            _lift("lateral_raises"),
            _lift("tricep_pushdowns"),
        ]

    return {
        2: [
            [
                _lift(squat, "main"),
                _lift("flat_press", "main"),
                _lift("pull_down", pull_role),
                _lift("hamstring_curl"),
                _lift("lateral_raises"),
                _lift("calf_raises"),
                _lift("back_extensions", set_limit=2),
            ],
            [
                hinge(),
                _lift(second_press, "main_aux" if strength else "main"),
                _lift(row, pull_role),
                _lift(second_squat, "main_aux"),
                _lift("barbell_curl"),
                _lift("tricep_pushdowns"),
            ],
        ],
        3: [
            [
                _lift(squat, "main"),
                _lift("flat_press", "main"),
                _lift(row, pull_role),
                _lift("hamstring_curl"),
                _lift("calf_raises"),
            ],
            [
                hinge(),
                _lift("pull_down", pull_role),
                _lift("shoulder_press", "main_aux"),
                _lift("rear_delts"),
                _lift("barbell_curl"),
            ],
            [
                _lift(second_press, "main"),
                _lift(second_squat, "main_aux"),
                _lift(other_row, "main_aux"),
                _lift("leg_extension"),
                _lift("lateral_raises"),
                _lift("tricep_pushdowns"),
                _lift("back_extensions", set_limit=2),
            ],
        ],
        4: [
            lower_a(),
            [
                _lift("flat_press", "main"),
                _lift(row, pull_role),
                _lift("pull_down", "main_aux"),
                _lift("lateral_raises"),
                _lift("tricep_pushdowns"),
            ],
            lower_b(),
            [
                _lift(second_press, "main"),
                _lift("pull_down", pull_role),
                _lift("shoulder_press", "main_aux"),
                _lift(other_row, "main_aux"),
                _lift("rear_delts"),
                _lift("barbell_curl"),
            ],
        ],
        5: [
            upper_a(),
            lower_a(),
            [
                _lift("pull_down", pull_role),
                _lift(other_row, "main_aux"),
                _lift("rear_delts"),
                _lift("barbell_curl"),
            ],
            [
                _lift(second_press, "main"),
                _lift("shoulder_press", "main_aux"),
                _lift("lateral_raises"),
                _lift("tricep_pushdowns"),
            ],
            lower_b(),
        ],
    }


def _cardio_program(rank):
    advanced = rank == "advanced"
    push = [
        _lift("flat_press", "main"),
        _lift("incline_press", "main_aux"),
    ]
    if advanced:
        push.append(_lift("shoulder_press", "main_aux", set_limit=2))
    push.extend([_lift("lateral_raises"), _lift("tricep_pushdowns")])

    return {
        3: [
            push,
            [
                _lift("pull_down", "main"),
                _lift("barbell_back_row" if advanced else "incline_bench_support_back_row"),
                _lift("rear_delts"),
                _lift("barbell_curl"),
                _lift("back_extensions", set_limit=1),
            ],
            [
                _lift("back_squat" if advanced else "leg_press", "main"),
                _lift("rdl", "main_aux", set_limit=2),
                _lift("leg_extension"),
                _lift("hamstring_curl"),
                _lift("calf_raises"),
            ],
        ],
    }


program = {
    goal: {rank: _standard_program(goal, rank) for rank in ("easy", "advanced")}
    for goal in ("hypertrophy", "strength", "balanced")
}
program["cardio"] = {rank: _cardio_program(rank) for rank in ("easy", "advanced")}


def normalize_program_goal(goal_input):
    goal_input = (goal_input or "hypertrophy").lower().strip()

    if goal_input in ["h", "hypertrophy", "muscle", "build muscle", "bodybuilding"]:
        return "hypertrophy"

    if goal_input in ["s", "strength", "build strength", "power"]:
        return "strength"

    if goal_input in ["b", "balance", "balanced", "hybrid"]:
        return "balanced"

    if goal_input in ["c", "cardio"]:
        return "cardio"

    raise ValueError("training goal must be one of: H/hypertrophy, S/strength, B/balanced, or C/cardio")


def normalize_rank(rank_input):
    rank_input = (rank_input or "").lower().strip()

    if rank_input in ["a", "advanced"]:
        return "advanced"

    if rank_input in ["e", "easy"]:
        return "easy"

    raise ValueError("rank_input must be one of: E/easy, A/advanced")


def user_program(rank_input, lifting_frequency_input, training_goal_input="hypertrophy"):
    goal_key = normalize_program_goal(training_goal_input)
    rank_key = normalize_rank(rank_input)

    if lifting_frequency_input not in program[goal_key][rank_key]:
        if goal_key == "cardio":
            raise ValueError("The cardio plan uses 3 lifting days and 2 cardio days.")
        raise ValueError("lifting_frequency_input must be one of: 2, 3, 4, 5")

    days = program[goal_key][rank_key][lifting_frequency_input]
    return [[exercise.copy() for exercise in day] for day in days]
