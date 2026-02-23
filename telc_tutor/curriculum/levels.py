"""CEFR/TELC level definitions: vocab ranges, exam focus, grammar milestones."""

CEFR_LEVELS = {
    "A1": {
        "telc_exam": "telc Deutsch A1",
        "vocab_min": 500,
        "vocab_max": 800,
        "written_min": 65,
        "oral_min": 15,
        "focus": "Simple everyday needs, greetings, numbers.",
    },
    "A2": {
        "telc_exam": "telc Deutsch A2",
        "vocab_min": 800,
        "vocab_max": 1200,
        "written_min": 70,
        "oral_min": 15,
        "focus": "Routine tasks, simple exchanges, past events.",
    },
    "B1": {
        "telc_exam": "telc Deutsch B1",
        "vocab_min": 1200,
        "vocab_max": 2500,
        "written_min": 140,
        "oral_min": 15,
        "focus": "Independent travel, expressing views, describing goals.",
    },
    "B2": {
        "telc_exam": "telc Deutsch B2",
        "vocab_min": 2500,
        "vocab_max": 4000,
        "written_min": 140,
        "oral_min": 15,
        "focus": "Explaining pros and cons, fluent interaction.",
    },
    "C1": {
        "telc_exam": "telc Deutsch C1",
        "vocab_min": 4000,
        "vocab_max": 10000,
        "written_min": 220,
        "oral_min": 16,
        "focus": "Spontaneous fluency, colloquialisms, high accuracy.",
    },
}

# Theme ID (from anki theme_XX) -> primary CEFR band (foundation = A1-A2, intermediate = B1-B2, advanced = C1)
THEME_CEFR = {
    **{t: "A1" for t in [1, 2]},
    **{t: "A2" for t in [3]},
    **{t: "B1" for t in range(4, 22)},
    **{t: "B2" for t in [22, 23]},
    24: "B1",  # New Words
    25: "B2",  # Exam Ready
}

GRAMMAR_MILESTONES = {
    "A1": ["noun gender", "present tense", "articles", "accusative", "basic plurals"],
    "A2": ["dative", "Perfekt", "simple past", "modal verbs present"],
    "B1": ["weil", "dass", "subordinate clauses", "modal verbs past", "future"],
    "B2": ["passive", "Konjunktiv II", "relative clauses", "indirect speech"],
    "C1": ["passive variants", "Konjunktiv I", "nominal style", "complex connectors"],
}


def get_level_for_theme(theme_id: int) -> str:
    return THEME_CEFR.get(theme_id, "B1")


def get_grammar_milestones(cefr: str) -> list[str]:
    return GRAMMAR_MILESTONES.get(cefr, [])
