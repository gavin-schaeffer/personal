from math import isfinite
from typing import Any, Dict, List, Optional, Tuple

from constants import percent_1rm_for_reps


BASE_KEY_ALIASES: Dict[str, str] = {}


def convert_to_onerpm(lifting_weight: float, reps: int, rir: int = 0) -> float:
    """Estimate a 1RM from a recent set and its estimated reps in reserve."""
    if not isfinite(lifting_weight) or lifting_weight <= 0 or reps < 1 or rir < 0:
        raise ValueError("Use a positive load and rep count and a nonnegative RIR.")
    estimate = lifting_weight / percent_1rm_for_reps(reps + rir)
    if not isfinite(estimate):
        raise ValueError("The estimated max is too large.")
    return estimate


def _prompt_estimated_max(exercise: Dict[str, Any]) -> Optional[float]:
    reps_note = " (reps per side)" if exercise.get("per_side") else ""
    print(f"\n{exercise['name']}{reps_note}")
    while True:
        entry = input("  Load in lb, reps, RIR (example 95 8 2, Enter to skip): ").strip()
        if not entry:
            return None

        try:
            load_text, reps_text, rir_text = entry.replace(",", " ").split()
            weight, reps, rir = float(load_text), int(reps_text), int(rir_text)
            if not 1 <= reps <= 30 or not 0 <= rir <= 5:
                raise ValueError
            return convert_to_onerpm(weight, reps, rir)
        except ValueError:
            print("Enter a positive load, 1 to 30 reps, and 0 to 5 RIR, or press Enter.")


def evaluate_selected_program(
    selected_program: List[List[Dict[str, Any]]],
    exercises_catalog: Dict[str, Dict[str, Any]],
) -> Tuple[List[List[Dict[str, Any]]], Dict[str, Optional[float]]]:
    """Collect one recent set per exercise, then attach the estimate to each occurrence."""
    keys_by_id = {id(exercise): key for key, exercise in exercises_catalog.items()}
    used = {}

    for day in selected_program:
        for exercise in day:
            key = keys_by_id.get(id(exercise)) or exercise.get("key")
            if key not in exercises_catalog:
                raise KeyError(f"Unknown exercise in the selected program: {exercise.get('name', key)}")
            exercise["key"] = key
            used[key] = exercises_catalog[key]

    if any(exercise.get("ask_input") for exercise in used.values()):
        print(
            "\nEnter a recent controlled work set for each exercise. "
            "RIR is the number of clean reps you think you had left. "
            "Use the same load convention each time, such as lb per dumbbell. "
            "Press Enter to choose the load by RIR."
        )

    values = {
        key: _prompt_estimated_max(exercise)
        for key, exercise in used.items()
        if exercise.get("ask_input")
    }

    # Optional catalog variants can derive an estimate from another selected lift.
    pending = {key: exercise for key, exercise in used.items() if key not in values}
    while pending:
        resolved = []
        for key, exercise in pending.items():
            source = exercise.get("mirror") or exercise.get("base")
            source = BASE_KEY_ALIASES.get(source, source)
            factor = 1 if exercise.get("mirror") else exercise.get("factor")
            if source not in values or factor is None:
                continue
            source_estimate = values[source]
            values[key] = None if source_estimate is None else source_estimate * float(factor)
            resolved.append(key)

        if not resolved:
            names = ", ".join(exercise["name"] for exercise in pending.values())
            raise RuntimeError(f"Missing a selected source exercise or load rule for: {names}")
        for key in resolved:
            del pending[key]

    for day in selected_program:
        for exercise in day:
            exercise["one_rm"] = values[exercise["key"]]

    return selected_program, values
