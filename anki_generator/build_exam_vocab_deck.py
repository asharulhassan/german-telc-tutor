#!/usr/bin/env python3
"""
Build a consolidated EXAM VOCAB deck from theme_01–theme_21 only.
- Includes: nouns, verbs, adjectives, adverbs only (no Redemittel, connectors, phrases).
- Source: all other decks (01–21). No theme_22, 23, 24.
- Output: exam_vocab_consolidated.tsv (separate from theme_25 cram deck) with tag Theme_Exam_Vocab.
- Cap at CRAM_TARGET for one-week cram; priority themes get more slots (Communication, Work, Education, Travel, Society, Adjectives, Time, Feelings).
"""
import csv
import os

OUTPUT_DIR = "anki_output"
TAG = "Theme_Exam_Vocab"
LEVEL_TAG = "A1-B1"
CRAM_TARGET = 400

# Theme number -> priority (higher = more useful for exam: email, debate, travel, work, education)
THEME_PRIORITY = {
    6: 10,   # Communication & Socializing
    7: 10,   # Work & Career
    8: 10,   # Education & School
    14: 9,   # Travel & Tourism
    19: 9,   # Society & Politics
    21: 9,   # Adjectives & Qualities
    3: 8,    # Time & Calendar
    5: 8,    # Feelings & Character
    9: 7,    # Health & Body
    11: 7,   # Money & Banking
    15: 7,   # Transport & Traffic
    4: 6,    # Family & Relationships
    10: 6,   # Housing & Living
    16: 6,   # Food & Drink
    17: 5,   # Media & Technology
    18: 5,   # Leisure & Hobbies
    12: 4,   # Nature & Animals
    13: 4,   # Environment & Climate
    1: 3,    # Basics & Identification
    2: 3,    # Daily Objects & Activities
    20: 3,   # Measurements & Shapes
}


def read_tsv_rows(path):
    rows = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f, delimiter="\t", quotechar='"')
        for row in reader:
            if len(row) >= 5:
                rows.append(row)
    return rows


def is_vocab_card(front):
    """Keep only Noun, Verb, Adjective, Adverb."""
    if not front or not isinstance(front, str):
        return False
    front = front.strip()
    return (
        "[Noun]" in front or
        "[Verb]" in front or
        "[Adjective]" in front or
        "[Adverb]" in front
    )


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Collect (theme_priority, theme_num, row) from themes 01–21, vocab only
    by_theme = {}
    for theme_num in range(1, 22):
        name = f"theme_{theme_num:02d}"
        # Filenames use underscores and partial names; match by prefix
        candidates = [f for f in os.listdir(OUTPUT_DIR) if f.startswith(name) and f.endswith(".tsv")]
        if not candidates:
            continue
        path = os.path.join(OUTPUT_DIR, candidates[0])
        try:
            rows = read_tsv_rows(path)
        except Exception as e:
            print(f"  Skip {candidates[0]}: {e}")
            continue
        vocab_rows = [row for row in rows if is_vocab_card(row[0] if row else "")]
        priority = THEME_PRIORITY.get(theme_num, 5)
        by_theme[theme_num] = (priority, vocab_rows)

    # Sort themes by priority (desc), then theme number
    sorted_themes = sorted(by_theme.keys(), key=lambda t: (-by_theme[t][0], t))

    seen_fronts = set()
    out_rows = []
    # Fill up to CRAM_TARGET by taking from high-priority themes first
    for theme_num in sorted_themes:
        _, rows = by_theme[theme_num]
        for row in rows:
            if len(out_rows) >= CRAM_TARGET:
                break
            front = (row[0].strip() if row else "") if row else ""
            if not front or front in seen_fronts:
                continue
            seen_fronts.add(front)
            row_copy = list(row)
            if len(row_copy) >= 4:
                row_copy[3] = TAG
            if len(row_copy) >= 5:
                row_copy[4] = LEVEL_TAG
            out_rows.append(row_copy)
        if len(out_rows) >= CRAM_TARGET:
            break

    # If under target, add remaining vocab from any theme (no priority)
    if len(out_rows) < CRAM_TARGET:
        for theme_num in sorted(by_theme.keys()):
            _, rows = by_theme[theme_num]
            for row in rows:
                if len(out_rows) >= CRAM_TARGET:
                    break
                front = (row[0].strip() if row else "") if row else ""
                if not front or front in seen_fronts:
                    continue
                seen_fronts.add(front)
                row_copy = list(row)
                if len(row_copy) >= 4:
                    row_copy[3] = EXAM_READY_TAG
                if len(row_copy) >= 5:
                    row_copy[4] = LEVEL_TAG
                out_rows.append(row_copy)

    out_path = os.path.join(OUTPUT_DIR, "exam_vocab_consolidated.tsv")
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL)
        for row in out_rows:
            writer.writerow(row)

    print(f"Consolidated exam vocab (nouns, verbs, adjectives, adverbs) from theme_01–21: {len(out_rows)} cards")
    print(f"Written: {out_path}")


if __name__ == "__main__":
    main()
