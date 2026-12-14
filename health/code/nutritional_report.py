from plan_input import bounded_number, validate_fields


# Intercept, age, height (cm), and weight (kg) coefficients from NASEM Table 5-16.
ENERGY_EQUATIONS = {
    "m": {
        "inactive": (753.07, -10.83, 6.50, 14.10),
        "low active": (581.47, -10.83, 8.30, 14.94),
        "active": (1004.82, -10.83, 6.52, 15.91),
        "very active": (-517.88, -10.83, 15.61, 19.11),
    },
    "f": {
        "inactive": (584.90, -7.01, 5.72, 11.71),
        "low active": (575.77, -7.01, 6.60, 12.14),
        "active": (710.25, -7.01, 6.54, 12.34),
        "very active": (511.83, -7.01, 9.07, 12.56),
    },
}
GOAL_LABELS = {"maintain": "Maintain weight", "gain": "Gain weight gradually", "lose": "Lose weight gradually"}
GOAL_REVIEW = {
    "maintain": "If the weekly trend stays steady and training feels good, keep your current intake.",
    "gain": "If your weekly average is flat after 2–3 weeks, add a small daily portion and review again.",
    "lose": "If the weekly average stays flat for 2–3 weeks and recovery feels good, make one small portion change. "
            "If performance drops or hunger is hard to manage, ease the deficit.",
}
NUTRITION_FIELDS = (
    "goal", "weight_lb", "maintenance_kcal", "sex", "age", "height", "activity", "adjustment",
    "other_cardio_days", "body_fat", "sleep", "lifting_years", "steps", "job",
)


def _height_cm(value):
    try:
        feet, inches = map(int, value.split(","))
        if not 1 <= feet <= 9 or not 0 <= inches < 12:
            raise ValueError
    except ValueError:
        raise ValueError("[nutrition] height must be feet,inches, for example 5,10.") from None
    return (feet * 12 + inches) * 2.54


def _parse_nutrition(settings):
    validate_fields(settings, "[nutrition]", NUTRITION_FIELDS)
    values = {key: str(value).strip().lower() for key, value in settings.items() if value is not None}
    choices = {
        "goal": ("maintain", "gain", "lose"),
        "adjustment": ("moderate", "aggressive"),
        "sex": ("m", "f", "other", "oth"),
        "activity": tuple(ENERGY_EQUATIONS["m"]),
        "job": ("sedentary", "moderate", "active"),
    }
    values["activity"] = values.get("activity", "").replace("_", " ").replace("-", " ")
    for key, options in choices.items():
        if values.get(key) and values[key] not in options:
            raise ValueError(f"[nutrition] {key} must be one of {', '.join(options)}.")

    numbers = {
        "age": (18, 120, int), "weight_lb": (1, 1500, float), "maintenance_kcal": (1000, 20000, float),
        "body_fat": (1, 75, float), "sleep": (0, 24, float), "lifting_years": (0, 120, float),
        "steps": (0, 100000, int), "other_cardio_days": (0, 7, int),
    }
    for key, (minimum, maximum, convert) in numbers.items():
        if values.get(key):
            values[key] = bounded_number(values[key], f"[nutrition] {key}", minimum, maximum, convert)
    if values.get("height"):
        values["height_cm"] = _height_cm(values["height"])
    if values.get("weight_lb"):
        values["weight_kg"] = values["weight_lb"] * 0.45359237
    return values


def _energy(values):
    observed = values.get("maintenance_kcal")
    if observed:
        return observed, "Based on the daily intake you entered for a period of stable weight."

    age = values.get("age") or 0
    height = values.get("height_cm")
    weight = values.get("weight_kg")
    activity = values.get("activity")
    equations = ENERGY_EQUATIONS.get(values.get("sex"))
    if age >= 19 and height and weight and equations and activity:
        intercept, age_coef, height_coef, weight_coef = equations[activity]
        estimate = intercept + age * age_coef + height * height_coef + weight * weight_coef
        return estimate, f"Estimated from your age, height, weight and {activity} activity level."
    return None, ""


def _metric(label, number, unit):
    return f"<div><dt>{label}</dt><dd>≈ {number:,} {unit}</dd></div>"


def render_nutrition(settings: dict, *, lift_days: int, run_days: int) -> str:
    """Render an offline nutrition guide with starting targets when inputs support them."""
    values = _parse_nutrition(settings)
    goal = values.get("goal") or "maintain"
    maintenance, energy_note = _energy(values)
    weight = values.get("weight_kg")
    height = values.get("height_cm")
    note = ""
    target = None
    loss_limited = goal == "lose" and bool(weight and height and weight / (height / 100) ** 2 < 18.5)
    if maintenance is not None:
        rate = 0.10 if values.get("adjustment") == "aggressive" else 0.05
        change = min(maintenance * rate, 250) * {"maintain": 0, "gain": 1, "lose": -1}[goal]
        target = round((maintenance + change) / 50) * 50
    # Very low targets need individual review when the person is also training.
    unsuitable = loss_limited or (target is not None and target < 1200)
    if unsuitable:
        target = None
        note = ("<p>These inputs are outside the range for a general calorie target. Consult a registered "
                "dietitian if you want an individual target.</p>")

    metrics = []
    protein = max(1, round(weight * 1.6)) if weight else None
    if target is not None:
        metrics.append(_metric("Calories per day", target, "kcal"))
    if protein is not None and (target is None or protein * 4 <= target * .35):
        metrics.append(_metric("Protein", protein, "g/day"))
    if target is not None:
        if protein is not None:
            fat = round(target * .25 / 9)
            carbs = round((target - protein * 4 - fat * 9) / 4)
            if carbs >= 130 and protein * 4 <= target * .35:
                metrics.extend((_metric("Carbs", carbs, "g/day"), _metric("Fat", fat, "g/day")))
            else:
                note += "<p>These inputs do not support a balanced macro split with this method.</p>"
        metrics.append(_metric("Fiber", round(target * .014), "g/day"))

    metrics_html = f'<dl class="nutrition-metrics">{"".join(metrics)}</dl>' if metrics else ""
    energy_html = ""
    if target is not None:
        source = "Reported maintenance" if values.get("maintenance_kcal") else "Estimated maintenance"
        baseline = round(maintenance / 50) * 50
        energy_html = (
            f"<p><strong>{source}.</strong> About {baseline:,} kcal/day. "
            f"{energy_note} Review your starting targets after 2–3 weeks.</p>"
        )
    fuel = "Include a source of protein at meals and add carbohydrates around longer or harder sessions."
    if run_days or values.get("other_cardio_days"):
        fuel += " Start runs hydrated and drink afterward according to thirst."
    elif lift_days:
        fuel += " If sessions feel flat, try a carbohydrate-containing meal or snack beforehand."
    review = GOAL_REVIEW["maintain" if unsuitable else goal]
    label = GOAL_LABELS[goal] if values.get("goal") and not unsuitable else "Fuel your training"

    return f"""<section id="nutrition" class="panel" aria-labelledby="nutrition-title">
  <h2 id="nutrition-title">Nutrition</h2>
  <p><strong>{label}.</strong> {fuel}</p>
  {metrics_html}{energy_html}{note}
  <details class="nutrition-check-in">
    <summary>Review after 2–3 weeks</summary>
    <p>Check workout energy, recovery and hunger. If weight is relevant to your goal, compare weekly averages
      taken under similar conditions. {review}</p>
    <label for="nutrition-review">Nutrition check-in notes</label>
    <textarea id="nutrition-review" rows="2" data-save-text></textarea>
  </details>
  <details class="nutrition-settings">
    <summary>Set up estimates</summary>
    <p>In the <code>[nutrition]</code> section of the training input, add <code>weight_lb</code> for a protein
      estimate. For daily calories, enter your usual <code>maintenance_kcal</code> from a period of stable weight,
      or provide <code>age</code> (19+), <code>sex</code> (M or F for the equation), <code>height</code>, and
      <code>activity</code>. Include work, walking and training when choosing inactive, low active, active or very
      active.</p>
    <p>Set <code>goal</code> to <code>maintain</code>, <code>gain</code> or <code>lose</code>.</p>
    <p>Sources include the <a href="https://www.nationalacademies.org/read/26818/chapter/7">National Academies energy equations</a>,
      <a href="https://pubmed.ncbi.nlm.nih.gov/28698222/">protein and resistance training research</a>, and
      <a href="https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating/dietary-reference-intakes/tables/reference-values-macronutrients.html">dietary reference intakes for macros</a>.</p>
  </details>
</section>"""
