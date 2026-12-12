from math import floor, isfinite
from typing import Any, Dict, List, Optional, Tuple

from constants import (
    PROGRAM_PRESCRIPTIONS,
    REST_INTERVALS_SECONDS,
    ROLE_TO_PRESCRIPTION,
    percent_1rm_for_reps,
    round_to,
)
from weekly_program import normalize_program_goal, normalize_rank


def normalize_training_goal(training_goal: str) -> str:
    goal = (training_goal or "hypertrophy").strip().lower().replace("-", " ").replace("_", " ")
    aliases = {
        "muscle building": "hypertrophy",
        "strength training": "strength",
        "strength building": "strength",
        "powerlifting": "strength",
        "strength and size": "balanced",
        "size and strength": "balanced",
    }
    return normalize_program_goal(aliases.get(goal, goal))


def normalize_role(role: str) -> str:
    clean = (role or "").strip().lower().replace("-", "_").replace(" ", "_")
    clean = ROLE_TO_PRESCRIPTION.get(clean, clean)
    if clean in REST_INTERVALS_SECONDS:
        return clean
    if clean in {"main__aux", "compound_aux"}:
        return "main_aux"
    return "aux"


def get_role_profile(
    role: str,
    training_goal: str = "hypertrophy",
) -> Tuple[List[int], List[int], Dict[int, float]]:
    profile = PROGRAM_PRESCRIPTIONS[normalize_training_goal(training_goal)][normalize_role(role)]
    return profile["sets"], profile["reps"], profile["rep_to_pct_1rm"]


def attach_weekly_prescriptions(
    selected_program: List[List[Dict[str, Any]]],
    default_round_to: Optional[float] = None,
    training_goal: str = "hypertrophy",
    *,
    rank: str = "advanced",
) -> List[List[Dict[str, Any]]]:
    goal = normalize_training_goal(training_goal)
    easy = normalize_rank(rank) == "easy"

    if default_round_to is not None and not (isfinite(default_round_to) and default_round_to > 0):
        raise ValueError("The load increment must be positive.")

    for day in selected_program:
        for exercise in day:
            if "one_rm" not in exercise:
                raise ValueError(f"Evaluate the recent set for {exercise['name']} before prescribing loads.")
            one_rm = exercise["one_rm"]
            if one_rm is not None and not (isinstance(one_rm, (int, float)) and isfinite(one_rm) and one_rm > 0):
                raise ValueError(f"Invalid estimated max for {exercise['name']}.")

            role = normalize_role(exercise.get("prescription_role") or exercise.get("role"))
            profile = PROGRAM_PRESCRIPTIONS[goal][role]
            rest = 240 if goal == "strength" and role == "main" else REST_INTERVALS_SECONDS[role]
            increment = default_round_to if default_round_to is not None else (2.5 if role == "aux" else round_to)
            weeks = []
            for week, (sets, reps, rir) in enumerate(
                zip(profile["sets"], profile["reps"], profile["rir"]), start=1
            ):
                if easy:
                    sets = max(min(sets, 2), sets - 1)
                    rir += 1
                    if goal == "strength" and role == "main":
                        reps = max(reps, 5)

                sets = min(sets, exercise.get("set_limit", sets))
                target_pct = percent_1rm_for_reps(reps + rir)
                weight = None
                if one_rm is not None:
                    suggested = floor(one_rm * target_pct / increment) * increment
                    if suggested > 0:
                        weight = suggested

                weeks.append({
                    "week": week,
                    "sets": sets,
                    "reps": reps,
                    "rir": rir,
                    "rest_seconds": rest,
                    "pct_1rm": weight / one_rm if weight is not None else None,
                    "weight": weight,
                })

            exercise["training_goal"] = goal
            exercise["prescription_role"] = role
            exercise["weeks"] = weeks

    return selected_program
