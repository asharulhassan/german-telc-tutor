#!/usr/bin/env python3
"""
Build B2-level zweiteilige Konnektoren (two-part connectors) TSV for Anki.
Each card includes GRAMMAR & STRUCTURE: Hauptsatz/Nebensatz, verb position,
where Part 1 and Part 2 go, and use case.
"""
import os
import csv

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "anki_output")
OUTPUT_FILE = "theme_22_Zweiteilige_Konnektoren.tsv"
DECK_TAG = "Theme_22_Exam Connectors"
LEVEL_TAG = "B2"

# B2 zweiteilige Konnektoren: (front, english, html_back)
# Part1 and Part2 positions and verb order are explained in each back.
ZWEITEILIGE_KONNEKTOREN = [
    {
        "front": "entweder … oder [Connector]",
        "english": "either … or",
        "grammar": (
            "<b>Hauptsatz or Nebensatz?</b> Both parts usually link two Hauptsätze (or two phrases in one sentence). "
            "No subordinate clause; both sides are main clauses or parallel elements.<br>"
            "<b>Position of Part 1 & Part 2:</b> „Entweder“ in the first clause (often at start or after verb); "
            "„oder“ introduces the second option. No comma before „oder“ when linking main clauses.<br>"
            "<b>Verb position:</b> Each clause has V2 (conjugated verb in position 2) if they are full main clauses.<br>"
            "<b>Use case:</b> Presents two alternatives; one of the two options applies."
        ),
        "example_de": "Entweder fahren wir mit dem Zug, oder wir nehmen das Auto.",
        "example_en": "Either we go by train, or we take the car.",
    },
    {
        "front": "weder … noch [Connector]",
        "english": "neither … nor",
        "grammar": (
            "<b>Hauptsatz or Nebensatz?</b> Both parts sit in one sentence linking two parallel elements or two Hauptsätze. "
            "No Nebensatz.<br>"
            "<b>Position of Part 1 & Part 2:</b> „Weder“ before the first element; „noch“ before the second. "
            "No comma between the two parts.<br>"
            "<b>Verb position:</b> One conjugated verb for both elements (V2 in main clause). "
            "If two clauses: each can have its own V2.<br>"
            "<b>Use case:</b> Negates both alternatives; neither the first nor the second applies."
        ),
        "example_de": "Ich mag weder Kaffee noch Tee.",
        "example_en": "I like neither coffee nor tea.",
    },
    {
        "front": "zwar … aber [Connector]",
        "english": "admittedly … but, it's true that … but",
        "grammar": (
            "<b>Hauptsatz or Nebensatz?</b> Two Hauptsätze. „Zwar“ is in the first main clause; „aber“ introduces the second.<br>"
            "<b>Position of Part 1 & Part 2:</b> „Zwar“ in the first clause (often after the verb or at start); "
            "comma before „aber“, then second Hauptsatz.<br>"
            "<b>Verb position:</b> V2 in both clauses (conjugated verb in position 2 in each).<br>"
            "<b>Use case:</b> Concession and contrast: you acknowledge something (zwar) then add a limiting or opposing point (aber)."
        ),
        "example_de": "Er hat zwar wenig Zeit, aber er hilft uns trotzdem.",
        "example_en": "He has little time, admittedly, but he still helps us.",
    },
    {
        "front": "nicht nur … sondern auch [Connector]",
        "english": "not only … but also",
        "grammar": (
            "<b>Hauptsatz or Nebensatz?</b> Can link two Hauptsätze or two parallel elements in one sentence. "
            "Comma before „sondern auch“ when it starts a new clause.<br>"
            "<b>Position of Part 1 & Part 2:</b> „Nicht nur“ in the first clause/element; "
            "„sondern auch“ introduces the second (stronger or additional) element.<br>"
            "<b>Verb position:</b> If two clauses: first clause V2, second clause V2 after „sondern auch“. "
            "If one sentence with two objects: one verb, verb in V2.<br>"
            "<b>Use case:</b> Addition with emphasis: the second part is at least as important as the first."
        ),
        "example_de": "Sie spricht nicht nur Deutsch, sondern auch Englisch und Französisch.",
        "example_en": "She speaks not only German but also English and French.",
    },
    {
        "front": "sowohl … als auch [Connector]",
        "english": "both … and",
        "grammar": (
            "<b>Hauptsatz or Nebensatz?</b> Usually one Hauptsatz with two parallel elements (no Nebensatz).<br>"
            "<b>Position of Part 1 & Part 2:</b> „Sowohl“ before the first element; „als auch“ before the second. "
            "No comma between them when linking words or short phrases.<br>"
            "<b>Verb position:</b> One conjugated verb (V2) for the whole sentence; subject and verb agree with both parts (plural if both are subjects).<br>"
            "<b>Use case:</b> Adds two equal elements; both apply in the same way."
        ),
        "example_de": "Er ist sowohl Lehrer als auch Musiker.",
        "example_en": "He is both a teacher and a musician.",
    },
    {
        "front": "je … desto [Connector]",
        "english": "the … the (proportional: the more … the more)",
        "grammar": (
            "<b>Hauptsatz or Nebensatz?</b> Two parts: „je“ introduces a subordinate-like first part (no conjunction); "
            "„desto“ (or „umso“) introduces the main part. Often analysed as two parallel frames.<br>"
            "<b>Position of Part 1 & Part 2:</b> „Je“ at the start of the first part; „desto“ (or „umso“) at the start of the second. "
            "Comma between the two parts.<br>"
            "<b>Verb position:</b> In the „je“-part the verb often goes to the end (like Nebensatz). "
            "In the „desto“-part the verb is in position 2 (Hauptsatz).<br>"
            "<b>Use case:</b> Proportional comparison: as X increases/decreases, Y increases/decreases."
        ),
        "example_de": "Je mehr du übst, desto besser wirst du.",
        "example_en": "The more you practise, the better you will get.",
    },
    {
        "front": "einerseits … andererseits [Connector]",
        "english": "on the one hand … on the other hand",
        "grammar": (
            "<b>Hauptsatz or Nebensatz?</b> Two Hauptsätze. „Einerseits“ in the first; „andererseits“ at the start of the second.<br>"
            "<b>Position of Part 1 & Part 2:</b> „Einerseits“ often at the start or after the verb of the first clause; "
            "comma, then „andererseits“ at the start of the second clause.<br>"
            "<b>Verb position:</b> V2 in both clauses.<br>"
            "<b>Use case:</b> Presents two contrasting or complementary aspects of the same topic."
        ),
        "example_de": "Einerseits will ich die Stelle, andererseits ist das Gehalt niedrig.",
        "example_en": "On the one hand I want the job, on the other hand the salary is low.",
    },
    {
        "front": "zum einen … zum anderen [Connector]",
        "english": "for one thing … for another",
        "grammar": (
            "<b>Hauptsatz or Nebensatz?</b> Two Hauptsätze (or two parallel phrases in one sentence).<br>"
            "<b>Position of Part 1 & Part 2:</b> „Zum einen“ in the first clause; „zum anderen“ in the second. "
            "Comma before „zum anderen“ when it starts the second clause.<br>"
            "<b>Verb position:</b> V2 in each clause if full clauses.<br>"
            "<b>Use case:</b> Lists two reasons, two aspects, or two options (similar to einerseits … andererseits)."
        ),
        "example_de": "Zum einen fehlt mir die Zeit, zum anderen habe ich kein Interesse.",
        "example_en": "For one thing I don't have the time, for another I'm not interested.",
    },
    {
        "front": "teils … teils [Connector]",
        "english": "partly … partly",
        "grammar": (
            "<b>Hauptsatz or Nebensatz?</b> Usually one Hauptsatz with two parallel „teils“-phrases.<br>"
            "<b>Position of Part 1 & Part 2:</b> „Teils“ before the first part; „teils“ before the second. "
            "Often „teils … teils“ with comma between.<br>"
            "<b>Verb position:</b> One verb (V2) for the whole sentence.<br>"
            "<b>Use case:</b> Something is true in part for one reason/aspect and in part for another."
        ),
        "example_de": "Die Teilnehmer waren teils Studenten, teils Berufstätige.",
        "example_en": "The participants were partly students, partly working people.",
    },
    {
        "front": "mal … mal / bald … bald [Connector]",
        "english": "sometimes … sometimes / now … now",
        "grammar": (
            "<b>Hauptsatz or Nebensatz?</b> One Hauptsatz with two parallel „mal“ or „bald“ elements.<br>"
            "<b>Position of Part 1 & Part 2:</b> „Mal“ (or „bald“) before the first alternative; "
            "second „mal“ (or „bald“) before the second. Comma between when two clauses.<br>"
            "<b>Verb position:</b> One verb for the sentence, or V2 in each if two full clauses.<br>"
            "<b>Use case:</b> Alternation: sometimes one thing, sometimes another (mal … mal more casual; bald … bald more formal)."
        ),
        "example_de": "Mal fährt er mit dem Rad, mal nimmt er den Bus.",
        "example_en": "Sometimes he cycles, sometimes he takes the bus.",
    },
    {
        "front": "halb … halb [Connector]",
        "english": "half … half (half one thing, half another)",
        "grammar": (
            "<b>Hauptsatz or Nebensatz?</b> One Hauptsatz; „halb … halb“ usually qualifies two nouns or two phrases.<br>"
            "<b>Position of Part 1 & Part 2:</b> „Halb“ before the first part; „halb“ before the second. "
            "No comma between when they refer to two parallel elements.<br>"
            "<b>Verb position:</b> One verb (V2) for the sentence.<br>"
            "<b>Use case:</b> Something is half one thing and half another (e.g. motivation, composition)."
        ),
        "example_de": "Seine Motivation war halb Neugier, halb Pflichtgefühl.",
        "example_en": "His motivation was half curiosity, half sense of duty.",
    },
    {
        "front": "nicht … sondern [Connector]",
        "english": "not … but (correction)",
        "grammar": (
            "<b>Hauptsatz or Nebensatz?</b> One sentence with two parallel parts: negation (nicht) and correction (sondern). "
            "Can be two Hauptsätze with comma before „sondern“.<br>"
            "<b>Position of Part 1 & Part 2:</b> „Nicht“ negates the first idea; „sondern“ introduces the correct alternative. "
            "Comma before „sondern“.<br>"
            "<b>Verb position:</b> One verb for the whole sentence (V2), or two clauses each with V2.<br>"
            "<b>Use case:</b> Corrects a wrong assumption: not X, but Y."
        ),
        "example_de": "Das ist nicht schwer, sondern nur ungewohnt.",
        "example_en": "It's not difficult, just unfamiliar.",
    },
    {
        "front": "umso … je [Connector] (umso + Komparativ, je …)",
        "english": "all the more … the (more/less) …",
        "grammar": (
            "<b>Hauptsatz or Nebensatz?</b> „Umso“ is in the main part (Hauptsatz); „je“ introduces the dependent part "
            "(verb at end, like Nebensatz). Often used with comparatives.<br>"
            "<b>Position of Part 1 & Part 2:</b> „Umso“ + comparative in the main clause; "
            "„je“ at the start of the dependent part. Comma between.<br>"
            "<b>Verb position:</b> After „umso“: V2 (Hauptsatz). After „je“: verb at end (Nebensatz-like).<br>"
            "<b>Use case:</b> Proportional: the more/less X, the more Y (alternative to je … desto)."
        ),
        "example_de": "Es wird umso schwieriger, je länger wir warten.",
        "example_en": "It gets all the harder the longer we wait.",
    },
]


def build_back(entry: dict) -> str:
    parts = [
        "<b>ENGLISH TRANSLATION:</b> " + entry["english"] + "<br><br>",
        "<b>GRAMMAR & STRUCTURE:</b><br>",
        entry["grammar"],
        "<br><br>",
        "<b>EXAM-FOCUSED SENTENCE:</b><br>",
        entry["example_de"] + "<br>",
        "<i>" + entry["example_en"] + "</i><br><br>",
    ]
    return "".join(parts)


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUT_DIR, OUTPUT_FILE)
    rows = []
    for e in ZWEITEILIGE_KONNEKTOREN:
        front = e["front"]
        english = e["english"]
        back = build_back(e)
        rows.append([front, english, back, DECK_TAG, LEVEL_TAG])
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL)
        for row in rows:
            w.writerow(row)
    print(f"Wrote {len(rows)} cards to {out_path}")


if __name__ == "__main__":
    main()
