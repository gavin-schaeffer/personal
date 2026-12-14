from math import floor, isclose, isfinite
from typing import Any, Dict, List, Optional

from constants import (
    BENCHMARK_WEEK,
    BUILD_PERCENTAGES_BY_RANK,
    BUILD_REPS_BY_ROLE,
    DEFAULT_LOAD_INCREMENTS,
    REST_INTERVALS_SECONDS,
    ROLE_TO_PRESCRIPTION,
    TAPER_WEEK,
    WORK_SETS_BY_RANK,
)
from weekly_program import normalize_program_goal, normalize_rank


# Each entry is benchmark reps, percentage-point change from week 7, and load cap.
BENCHMARK_BY_ROLE = {
    "main": (3, 2, 90),
    "main_aux": (8, 0, 74),
    "aux": (12, 0, 63),
}


def normalize_role(role: str) -> str:
    clean = (role or "").strip().lower().replace("-", "_").replace(" ", "_")
    clean = ROLE_TO_PRESCRIPTION.get(clean, clean)
    if clean in {"main__aux", "compound_aux"}:
        return "main_aux"
    return clean if clean in BUILD_REPS_BY_ROLE else "aux"


def _round_load(one_rm, percentage, increment):
    if one_rm is None:
        return None
    target = one_rm * (percentage / 100)
    steps = target / increment
    if not isfinite(steps):
        raise ValueError("The load step is too small relative to the estimated max.")
    nearest = round(steps)
    whole_steps = nearest if isclose(steps, nearest, rel_tol=0, abs_tol=1e-10) else floor(steps)
    return whole_steps * increment or None


def _work_row(week, sets, reps, rest, weight, one_rm, *, benchmark=False, check_only=False):
    return {
        "week": week,
        "sets": sets,
        "reps": reps,
        "rest_seconds": rest,
        "pct_1rm": weight / one_rm if weight is not None else None,
        "weight": weight,
        "benchmark": benchmark,
        "check_only": check_only,
    }


def attach_weekly_prescriptions(
    selected_program: List[List[Dict[str, Any]]],
    default_round_to: Optional[float] = None,
    training_goal: str = "strength",
    *,
    rank: str = "beginner",
) -> List[List[Dict[str, Any]]]:
    goal = normalize_program_goal(training_goal)
    level = normalize_rank(rank)
    if default_round_to is not None and not (isfinite(default_round_to) and default_round_to > 0):
        raise ValueError("The load increment must be positive.")

    occurrences = {}
    for day in selected_program:
        for exercise in day:
            if "one_rm" not in exercise:
                raise ValueError(f"Apply a baseline for {exercise['name']} before prescribing loads.")
            one_rm = exercise["one_rm"]
            if one_rm is not None and not (isinstance(one_rm, (int, float)) and isfinite(one_rm) and one_rm > 0):
                raise ValueError(f"Invalid estimated max for {exercise['name']}.")
            exercise["training_goal"] = goal
            exercise["prescription_role"] = normalize_role(
                exercise.get("prescription_role") or exercise.get("role")
            )
            occurrences.setdefault(exercise.get("key") or exercise["name"], []).append(exercise)

    for group in occurrences.values():
        _prescribe_movement(group, level, default_round_to)
    return selected_program


def _prescribe_movement(group, level, default_round_to):
    one_rm = group[0]["one_rm"]
    increment = group[0].get("load_increment")
    roles = {exercise["prescription_role"] for exercise in group}
    profiles = BUILD_PERCENTAGES_BY_RANK[level]
    # When a movement covers two slots, the higher-rep slot limits its shared load.
    build_percentages = tuple(min(percentages) for percentages in zip(*(profiles[role] for role in roles)))
    modified = any(exercise.get("modified") for exercise in group)
    load_scale = 0.9 if modified else 1
    if increment is None:
        increment = default_round_to or min(DEFAULT_LOAD_INCREMENTS[role] for role in roles)
    if not (isfinite(increment) and increment > 0):
        raise ValueError("The load increment must be positive.")

    build_weights = [_round_load(one_rm, pct * load_scale, increment) for pct in build_percentages]
    taper_weight = _round_load(one_rm, build_percentages[0] * 0.95 * load_scale, increment)

    for index, exercise in enumerate(group):
        role = exercise["prescription_role"]
        rep_targets = BUILD_REPS_BY_ROLE[role]
        rest = REST_INTERVALS_SECONDS[role]
        sets = WORK_SETS_BY_RANK[level][role]
        sets = min(sets, exercise.get("set_limit", sets))
        if modified:
            sets = max(1, sets - 1)

        weeks = []
        for week, (reps, weight) in enumerate(zip(rep_targets, build_weights), start=1):
            # Equipment rounding can repeat a load. Hold reps until the load rises.
            if weeks and weight is not None and weight == weeks[-1]["weight"]:
                reps = max(reps, weeks[-1]["reps"])
            weeks.append(_work_row(week, sets, reps, rest, weight, one_rm))

        weeks.append(_work_row(TAPER_WEEK, max(1, sets // 2), rep_targets[-1], rest, taper_weight, one_rm))
        if index == 0:
            reps, extra_percentage, cap = BENCHMARK_BY_ROLE[role]
            benchmark_weight = None
            if modified:
                reps, benchmark_weight = rep_targets[-1], taper_weight
            elif build_weights[-1] is not None:
                percentage = min(build_percentages[-1] + extra_percentage, cap)
                benchmark_weight = _round_load(one_rm, percentage, increment)
            weeks.append(_work_row(
                BENCHMARK_WEEK, 1, reps, rest, benchmark_weight, one_rm,
                benchmark=True, check_only=modified,
            ))
        else:
            weeks.append(_work_row(BENCHMARK_WEEK, 0, 0, rest, None, one_rm))
        exercise["weeks"] = weeks
