from math import isfinite
from typing import Any, Dict, List, Optional


BASELINE_FIELDS = ("one_rm", "baseline_load", "baseline_reps", "load_increment")
MAX_BASELINE_REPS = 20


def convert_to_onerpm(lifting_weight: float, reps: int) -> Optional[float]:
    """Estimate a max from a recent set. Zero external load has no estimate."""
    if not isfinite(lifting_weight) or lifting_weight < 0 or not 1 <= reps <= MAX_BASELINE_REPS:
        raise ValueError(f"Use a nonnegative load and 1 to {MAX_BASELINE_REPS} reps.")
    if lifting_weight == 0:
        return None
    estimate = lifting_weight if reps == 1 else lifting_weight * (1 + reps / 30)
    if not isfinite(estimate):
        raise ValueError("The estimated max is too large.")
    return estimate


def parse_baseline(entry: str) -> Optional[Dict[str, Any]]:
    """Read load and reps, with an optional equipment increment. Blank skips the lift."""
    parts = entry.replace(",", " ").split()
    if not parts:
        return None

    try:
        if len(parts) not in (2, 3):
            raise ValueError
        weight, reps = float(parts[0]), int(parts[1])
        increment = float(parts[2]) if len(parts) == 3 else None
    except ValueError:
        raise ValueError("Enter load and reps, followed by an optional load step. Example 95 8 5.") from None

    estimate = convert_to_onerpm(weight, reps)
    if increment is not None:
        if not (isfinite(increment) and increment > 0):
            raise ValueError("Use a positive load step.")
        if estimate is not None and not isfinite(estimate / increment):
            raise ValueError("The load step is too small for this load.")

    return {
        "one_rm": estimate,
        "baseline_load": weight,
        "baseline_reps": reps,
        "load_increment": increment,
    }


def apply_baselines(
    selected_program: List[List[Dict[str, Any]]],
    baselines: Dict[str, Optional[Dict[str, Any]]],
) -> List[List[Dict[str, Any]]]:
    """Attach each parsed baseline to every occurrence of its selected exercise key."""
    for day in selected_program:
        for exercise in day:
            baseline = baselines.get(exercise["key"]) or {}
            exercise.update({field: baseline.get(field) for field in BASELINE_FIELDS})
    return selected_program
