from configparser import ConfigParser, Error as ConfigError
from dataclasses import dataclass
from datetime import date
from math import isfinite
from sys import float_info

from exercises import EXERCISES
from lifting_calculations.weight_lifting_program import parse_baseline
from weekly_program import normalize_program_goal, normalize_rank


END_MARKER = "END TRAINING PLAN"
MAX_INPUT_SIZE = 128_000
MAX_LOGGED_REPS = 999


@dataclass
class TrainingInput:
    name: str
    focus: str
    lifting_days: int
    lifting_level: str
    start_date: date | None
    cycle: int
    adjustments: dict
    lifts: dict
    running: dict | None
    log: dict
    nutrition: dict


def bounded_number(value, label, minimum, maximum, convert=float):
    try:
        number = convert(value)
        if isfinite(number) and minimum <= number <= maximum:
            return number
    except (ValueError, OverflowError):
        pass
    raise ValueError(f"{label} must be between {minimum} and {maximum}.")


def _minutes(value):
    if ":" not in value:
        return float(value)
    minutes, seconds = value.split(":")
    seconds = int(seconds)
    if not 0 <= seconds < 60:
        raise ValueError
    return int(minutes) + seconds / 60


def _parse_running(values, label="[running]"):
    validate_fields(values, label, ("miles", "minutes", "continuous_minutes", "effort"))
    if not any(values.values()):
        return None
    minutes = bounded_number(values.get("minutes") or "", f"{label} minutes", 1 / 60, 600, _minutes)
    miles = values.get("miles")
    continuous = values.get("continuous_minutes")
    effort = (values.get("effort") or "easy").lower()
    if effort not in {"easy", "hard"}:
        raise ValueError(f"{label} effort must be easy or hard.")
    return {
        "minutes": minutes,
        "miles": bounded_number(miles, f"{label} miles", 0, 100) if miles else None,
        "continuous_minutes": bounded_number(continuous, f"{label} continuous_minutes", 0, minutes, _minutes)
        if continuous else None,
        "effort": effort,
    }


def validate_fields(values, section, allowed):
    unexpected = values.keys() - set(allowed)
    if unexpected:
        raise ValueError(f"Unknown field in {section}: {', '.join(sorted(unexpected))}.")


def _read_log(values):
    log = {}
    for key, value in values.items():
        try:
            day_text, movement, *set_numbers = key.split(".")
            day = date.fromisoformat(day_text)
            if day.isoformat() != day_text:
                raise ValueError
        except ValueError:
            raise ValueError(f"Use YYYY-MM-DD.exercise_key for [log] entry {key}.") from None
        if set_numbers:
            number, *extra = set_numbers
            if (extra or movement == "run" or not number.isascii() or not number.isdecimal()
                    or number.startswith("0") or number == "1" or len(number) > 16):
                raise ValueError(f"Use .2, .3, and so on for extra sets in [log] entry {key}.")
        if movement == "run":
            parts = value.split()
            if len(parts) != 4 or parts[1] == "-":
                raise ValueError(f"[log] {key} needs miles, minutes, continuous minutes, and effort.")
            _parse_running(dict(zip(("miles", "minutes", "continuous_minutes", "effort"),
                                    (part if part != "-" else "" for part in parts))), f"[log] {key}")
        elif movement not in EXERCISES:
            raise ValueError(f"Unknown exercise in [log]: {movement}.")
        else:
            fields = value.split()
            if len(fields) != 2:
                raise ValueError(f"[log] {key} needs weight and reps.")
            load, reps = fields
            bounded_number(load, f"[log] {key} weight", 0, float_info.max)
            bounded_number(reps, f"[log] {key} reps", 1, MAX_LOGGED_REPS, int)
        log[key] = value
    return log


def read_training_input(lines):
    """Read a pasted block up through its end marker."""
    body = []
    size = 0
    for line in lines:
        line = line.replace("\x1b[200~", "").replace("\x1b[201~", "").lstrip("\ufeff")
        if line.strip() == END_MARKER:
            return _parse_training_input("".join(body))
        size += len(line)
        if size > MAX_INPUT_SIZE:
            raise ValueError("The training input is too long.")
        body.append(line)
    raise ValueError(f"Paste the complete training input, including {END_MARKER}.")


def _parse_training_input(text):
    config = ConfigParser(interpolation=None, delimiters=("=",), empty_lines_in_values=False)
    try:
        config.read_string(text)
    except ConfigError as error:
        raise ValueError(f"Check the training input format. {error}") from None
    sections = {section: dict(config.items(section)) for section in config.sections()}
    if config.defaults() or any(line.strip() == "[DEFAULT]" for line in text.splitlines()):
        raise ValueError("The training input does not use [DEFAULT].")
    validate_fields(sections, "the training input", ("plan", "lifts", "adjustments", "running", "log", "nutrition"))
    if "plan" not in sections:
        raise ValueError("Include a [plan] section from the template or report export.")
    plan = sections["plan"]
    validate_fields(plan, "[plan]", ("name", "focus", "lifting_days", "lifting_level", "start_date", "cycle"))
    if any("\n" in value for section in sections.values() for value in section.values()):
        raise ValueError("Put each setting and result on a single line.")
    focus = normalize_program_goal(plan.get("focus") or "strength")
    min_days, max_days = (1, 3) if focus == "cardio" else (2, 5)
    days = bounded_number(plan.get("lifting_days") or "3", "Lifting days", min_days, max_days, int)
    level = normalize_rank(plan.get("lifting_level") or "beginner")
    cycle = bounded_number(plan.get("cycle") or "1", "Cycle", 1, 9999, int)
    start = None
    if start_text := plan.get("start_date"):
        try:
            start = date.fromisoformat(start_text)
            if start.isoformat() != start_text or start.weekday() != 0:
                raise ValueError
        except ValueError:
            raise ValueError("Start date must be a Monday written YYYY-MM-DD.") from None

    lifts = {}
    for key, entry in sections.get("lifts", {}).items():
        if key not in EXERCISES:
            raise ValueError(f"Unknown exercise in [lifts]: {key}.")
        try:
            lifts[key] = parse_baseline(entry)
        except ValueError as error:
            raise ValueError(f"{EXERCISES[key]['name']} in [lifts]: {error}") from None

    adjustments = {}
    for movement, value in sections.get("adjustments", {}).items():
        if movement not in EXERCISES:
            raise ValueError(f"Unknown exercise in [adjustments]: {movement}.")
        if value:
            replacement = movement if value.lower() == "lighter" else value.lower()
            if replacement != "skip" and replacement not in EXERCISES:
                raise ValueError(f"Unknown substitute in [adjustments]: {replacement}.")
            adjustments[movement] = None if replacement == "skip" else replacement

    return TrainingInput(
        name=plan.get("name") or "My Training", focus=focus, lifting_days=days, lifting_level=level,
        start_date=start, cycle=cycle, adjustments=adjustments, lifts=lifts,
        running=_parse_running(sections.get("running", {})), log=_read_log(sections.get("log", {})),
        nutrition={key: value for key, value in sections.get("nutrition", {}).items() if value},
    )
