from math import isfinite


CARDIO_DAY_OFFSETS = (1, 3)

CARDIO_SESSION_GUIDE = (
    "Start with an easy walk for up to 5 minutes, then do the listed session. "
    "The listed time includes walk breaks during your workout. Finish with an easy cooldown walk. "
    "Keep the jog easy enough to speak in full sentences. Slow down or walk when talking becomes difficult."
)

CARDIO_RECOVERY_GUIDE = (
    "Move up after both sessions feel comfortable and your legs recover for lifting. "
    "Repeat the week or shorten your next session if fatigue carries over. "
    "Avoid sudden jumps in how far you go in a session. Track time, distance, and effort to see your progress. "
    "Stop a run that brings on pain. Consult a qualified medical professional if pain or injury limits running. "
    "Keep both sessions light during the strength assessment week."
)

_ASSESSMENT_WEEK = (
    "Walk up to 10 min at an easy pace.",
    "Walk up to 10 min at an easy pace. Skip the walk if you need more recovery for the lift assessment.",
)

# Weeks 4 and 8 repeat the previous dose to give the runner time to adapt.
_BUILD_STEPS = (0, 1, 2, 2, 3, 4, 5, 5)


def _number(baseline, key):
    value = baseline.get(key)
    if value is None or value == "":
        return None
    try:
        value = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"Enter a number for {key.replace('_', ' ')}.") from exc
    if not isfinite(value) or value < 0 or (value == 0 and key == "minutes"):
        raise ValueError(f"Enter a valid value for {key.replace('_', ' ')}.")
    return value


def format_baseline_pace(baseline):
    """Format the observed average pace, including any walk breaks."""
    if not baseline:
        return None
    miles = _number(baseline, "miles")
    minutes = _number(baseline, "minutes")
    if not miles or minutes is None:
        return None
    seconds = minutes / miles * 60
    if not isfinite(seconds) or seconds < 1:
        return None
    mins, secs = divmod(round(seconds), 60)
    return f"{mins}:{secs:02d} per mile"


def _floor_seconds(seconds, unit):
    return int(seconds // unit) * unit


def _duration(seconds):
    minutes, seconds = divmod(seconds, 60)
    if not minutes:
        return f"{seconds} sec"
    if not seconds:
        return f"{minutes} min"
    return f"{minutes} min {seconds} sec"


def _beginner_weeks():
    first_week = ("Walk 10 min at an easy pace.", "Walk 10 min at an easy pace.")
    intervals = ((5, 30), (6, 30), (5, 45), (5, 60), (5, 75), (5, 90), (5, 100))
    weeks = [first_week]
    for rounds, jog_seconds in intervals:
        jog = _duration(jog_seconds)
        weeks.append((
            f"Do {rounds} rounds of {jog} easy jogging and 2 min walking.",
            f"Do {rounds - 1} rounds of {jog} easy jogging and 2 min walking.",
        ))
    return tuple(weeks)


def _continuous_weeks(continuous, hard):
    starting_minutes = min(40, continuous * (0.60 if hard else 0.85))
    start_seconds = _floor_seconds(starting_minutes * 60, 30)
    increase = max(30, min(120, _floor_seconds(start_seconds * 0.08, 30)))
    weeks = []
    for step in _BUILD_STEPS:
        long_session = min(45 * 60, start_seconds + increase * step)
        short_session = _floor_seconds(long_session * 0.72, 30)
        weeks.append(tuple(
            f"Jog {_duration(seconds)} at an easy, conversational effort. Take walk breaks as needed."
            for seconds in (long_session, short_session)
        ))
    return tuple(weeks)


def _run_walk_weeks(minutes, continuous, hard):
    start_seconds = max(30, _floor_seconds(min(32, minutes * (0.60 if hard else 0.80)) * 60, 15))
    if continuous is None:
        starting_bout = min(1, minutes * (0.04 if hard else 0.06))
    else:
        starting_bout = continuous * (0.50 if hard else 0.70)
    jog_seconds = max(10, _floor_seconds(min(6, starting_bout, start_seconds / 180) * 60, 5))
    total_increase = max(15, min(90, _floor_seconds(start_seconds * 0.08, 15)))
    jog_increase = max(5, min(30, _floor_seconds(jog_seconds * 0.20, 5)))
    weeks = []
    for step in _BUILD_STEPS:
        long_session = min(40 * 60, start_seconds + total_increase * step)
        short_session = max(30, _floor_seconds(long_session * 0.78, 15))
        jog = _duration(jog_seconds + jog_increase * step)
        weeks.append(tuple(
            f"Spend {_duration(seconds)} alternating {jog} of easy jogging and 2 min of walking. "
            "Start with a jog and walk through any time left at the end."
            for seconds in (long_session, short_session)
        ))
    return tuple(weeks)


def build_cardio_weeks(baseline):
    """Return nine Tuesday/Thursday session pairs and an inferred running level.

    Session elapsed time covers the main workout and its walk breaks. Report the
    longest continuous easy jog separately when known. Distance records the
    user's baseline pace and does not set a training speed.
    """
    baseline = baseline or {}
    minutes = _number(baseline, "minutes")
    continuous = _number(baseline, "continuous_minutes")
    _number(baseline, "miles")
    effort = str(baseline.get("effort") or "easy").strip().lower()
    if effort not in {"easy", "hard"}:
        raise ValueError("Choose easy or hard for baseline running effort.")
    if minutes is not None and continuous is not None and continuous > minutes:
        raise ValueError("Continuous jogging minutes must fit within elapsed workout minutes.")

    hard = effort == "hard"
    if minutes is None:
        weeks, level = _beginner_weeks(), "beginner"
    elif continuous is not None and continuous >= 12:
        weeks = _continuous_weeks(continuous, hard)
        level = "advanced" if continuous >= 25 and not hard else "medium"
    else:
        weeks = _run_walk_weeks(minutes, continuous, hard)
        level = "medium" if not hard and continuous is not None and continuous >= 4 else "beginner"
        if continuous == 0:
            walk = _duration(max(15, _floor_seconds(min(minutes, 10) * 60, 15)))
            first_week = (f"Walk {walk} at an easy pace.", f"Walk {walk} at an easy pace.")
            weeks = (first_week, *weeks[:-1])

    return weeks + (_ASSESSMENT_WEEK,), level
