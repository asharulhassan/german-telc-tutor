"""Theme IDs and names aligned with anki_generator THEMES."""

THEME_IDS = {
    1: "Basics & Identification",
    2: "Daily Objects & Activities",
    3: "Time & Calendar",
    4: "Family & Relationships",
    5: "Feelings & Character",
    6: "Communication & Socializing",
    7: "Work & Career",
    8: "Education & School",
    9: "Health & Body",
    10: "Housing & Living",
    11: "Money & Banking",
    12: "Nature & Animals",
    13: "Environment & Climate",
    14: "Travel & Tourism",
    15: "Transport & Traffic",
    16: "Food & Drink",
    17: "Media & Technology",
    18: "Leisure & Hobbies",
    19: "Society & Politics",
    20: "Measurements & Shapes",
    21: "Adjectives & Qualities",
    22: "Exam Connectors",
    23: "Redemittel",
    24: "New Words",
    25: "Exam Ready",
}


def get_theme_name(theme_id: int) -> str:
    return THEME_IDS.get(theme_id, "Unknown")
