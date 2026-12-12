EASY_SESSIONS = (
    "Walk at a comfortable pace for 10 min.",
    "5 rounds of 30 sec easy jogging and 2 min walking.",
    "6 rounds of 30 sec easy jogging and 2 min walking.",
    "6 rounds of 45 sec easy jogging and 1 min 45 sec walking.",
    "6 rounds of 1 min easy jogging and 1 min 45 sec walking.",
    "6 rounds of 1 min 30 sec easy jogging and 1 min 45 sec walking.",
    "6 rounds of 2 min easy jogging and 1 min 30 sec walking.",
    "5 rounds of 3 min easy jogging and 1 min 30 sec walking.",
)

# Main-workout minutes, including any walk breaks. Each pair is Tuesday, Thursday.
MEDIUM_MINUTES = (
    (18, 12),
    (20, 14),
    (22, 15),
    (18, 12),  # Lighter week
    (24, 16),
    (26, 17),
    (28, 18),
    (30, 19),
)

# Each pair is (Tuesday main workout, Thursday main workout).
ADVANCED_SESSIONS = (
    ("Run 24 min easy.", "Run 18 min easy."),
    ("Run 26 min easy.", "Run 19 min easy."),
    ("Run 28 min easy.", "Run 20 min easy."),
    ("Run 24 min easy for a lighter week.", "Run 18 min easy."),
    ("Run 30 min easy.", "Run 21 min easy."),
    ("Run 32 min easy.", "Run 22 min easy."),
    ("Run 34 min easy.", "Run 23 min easy."),
    ("Run 35 min easy.", "Run 24 min easy."),
)

CARDIO_WEEKS = {
    "easy": tuple((session, session) for session in EASY_SESSIONS),
    "medium": tuple(
        tuple(
            f"Spend {minutes} min at an easy jog, with short walk breaks as needed."
            for minutes in week
        )
        for week in MEDIUM_MINUTES
    ),
    "advanced": ADVANCED_SESSIONS,
}

CARDIO_DAY_OFFSETS = (1, 3)
CARDIO_LIFT_TITLES = {0: "Push", 2: "Pull", 4: "Legs"}

CARDIO_SESSION_GUIDE = (
    "On a treadmill or a flat outdoor route, start with a 5-minute walk. "
    "Keep the jog or run easy enough to speak in full sentences. "
    "If talking gets hard, take a short walk break and count it in the workout time. "
    "Start your cooldown walk when the main workout ends or when you reach "
    "40 minutes or 3.25 miles, whichever comes first. Walk for up to 5 minutes. "
    "End the session at 45 minutes or 3.5 miles, whichever comes first. "
    "Count all walking and running toward both limits."
)

CARDIO_RECOVERY_GUIDE = (
    "Walk on Thursday if your legs feel tired before Friday's leg session. "
    "Use Saturday and Sunday for rest or light walking. "
    "Repeat the current week if it felt taxing. "
    "After week 8, use the last week you completed comfortably for maintenance."
)


def normalize_cardio_rank(value: str) -> str:
    rank = value.strip().lower()
    abbreviations = {"e": "easy", "m": "medium", "a": "advanced"}
    rank = abbreviations.get(rank, rank)
    if rank not in CARDIO_WEEKS:
        raise ValueError("Running level must be Easy (E), Medium (M), or Advanced (A).")
    return rank