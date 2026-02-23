#!/usr/bin/env python3
"""
Add GRAMMAR & STRUCTURE section to theme_22 connector cards ([Conjunction] and [Adverb])
that don't have it yet. Then optionally rebuild Exam Ready deck.
"""
import csv
import os
import re

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "anki_output")
THEME_22_PATH = os.path.join(OUTPUT_DIR, "theme_22_Exam_Connectors.tsv")

# Grammar blurbs: headword (lower) -> HTML content for GRAMMAR & STRUCTURE (no outer <b> tag).
# Subordinating conjunctions: introduce Nebensatz, verb at end.
GRAMMAR_LOOKUP = {
    "dass": "Hauptsatz or Nebensatz? Introduces a <b>Nebensatz</b> (subordinate clause). Comma before „dass“. Verb position: conjugated verb at <b>end</b> of the Nebensatz. Subject: after „dass“. Use case: reporting, fact, opinion (e.g. Ich weiß, dass …).",
    "weil": "Hauptsatz or Nebensatz? Introduces a <b>Nebensatz</b> (reason). Comma before „weil“. Verb position: conjugated verb at <b>end</b>. Subject: after „weil“. Use case: reason/cause.",
    "obwohl": "Hauptsatz or Nebensatz? Introduces a <b>Nebensatz</b> (concession). Comma before „obwohl“. Verb at <b>end</b>. Use case: contrast/concession (although).",
    "damit": "Hauptsatz or Nebensatz? Introduces a <b>Nebensatz</b> (purpose). Comma before „damit“. Verb at <b>end</b>. Use case: purpose/aim (so that).",
    "wenn": "Hauptsatz or Nebensatz? Introduces a <b>Nebensatz</b> (condition/time). Comma before „wenn“. Verb at <b>end</b>. Use case: if / when (repeated).",
    "falls": "Hauptsatz or Nebensatz? Introduces a <b>Nebensatz</b> (condition). Comma before „falls“. Verb at <b>end</b>. Use case: if (conditional).",
    "als": "Hauptsatz or Nebensatz? Introduces a <b>Nebensatz</b> (past time). Comma before „als“. Verb at <b>end</b>. Use case: when (past, one-off).",
    "bevor": "Hauptsatz or Nebensatz? Introduces a <b>Nebensatz</b>. Comma before „bevor“. Verb at <b>end</b>. Use case: before.",
    "nachdem": "Hauptsatz or Nebensatz? Introduces a <b>Nebensatz</b>. Comma before „nachdem“. Verb at <b>end</b>. Use case: after.",
    "indem": "Hauptsatz or Nebensatz? Introduces a <b>Nebensatz</b> (method). Comma before „indem“. Verb at <b>end</b>. Use case: by …-ing.",
    "sodass": "Hauptsatz or Nebensatz? Introduces a <b>Nebensatz</b> (result). Comma before „sodass“. Verb at <b>end</b>. Use case: so that (result).",
    "als ob": "Hauptsatz or Nebensatz? Introduces a <b>Nebensatz</b> (unreal comparison). Comma before „als ob“. Verb at <b>end</b> (often Konjunktiv II). Use case: as if.",
    "je … desto …": "Two-part: „je“-part is dependent (verb at end); „desto“-part is Hauptsatz (V2). Comma between. Use case: the more … the more.",
}
# Coordinating: link Hauptsätze; no comma before in German (or comma before but still V2 in second clause).
for w in ("und", "aber", "oder", "denn", "sondern"):
    GRAMMAR_LOOKUP[w] = (
        "Hauptsatz or Nebensatz? Links two <b>Hauptsätze</b> (main clauses). "
        "Verb position: <b>V2</b> in each clause (conjugated verb in position 2). "
        "Subject: normal position in each clause. Use case: coordination (and/but/or/for/correction)."
    )
# Connector adverbs / adverbial: Hauptsatz, V2 after the adverb.
ADVERB_TEMPLATE = (
    "Hauptsatz or Nebensatz? Used in a <b>Hauptsatz</b>. "
    "Verb position: <b>V2</b>—conjugated verb in position 2; the connector often starts the clause (then verb follows). "
    "Subject: after the connector or verb. Use case: connector adverb (reason, contrast, addition, etc.)."
)
for w in (
    "allerdings", "also", "außerdem", "daher", "dann", "deshalb", "deswegen",
    "trotzdem", "jedoch", "auch", "eben", "ebenso", "halt", "doch", "andererseits",
    "eventuell", "jemals", "kaum", "dafür", "dann", "vor allem", "entweder ... oder",
):
    GRAMMAR_LOOKUP[w] = ADVERB_TEMPLATE


def headword_from_front(front: str) -> str:
    """Extract headword from front, e.g. 'aber [Conjunction]' -> 'aber'."""
    s = (front or "").strip()
    for suffix in (" [Conjunction]", " [Adverb]", " [Phrase]"):
        if s.endswith(suffix):
            return s[: -len(suffix)].strip().lower()
    return s.lower()


def inject_grammar_section(back: str, grammar_html: str) -> str:
    """Insert GRAMMAR & STRUCTURE after ENGLISH TRANSLATION (first br><br>)."""
    if not grammar_html or "GRAMMAR & STRUCTURE" in back:
        return back
    # Insert after first "</b> ... <br><br>" (ENGLISH TRANSLATION block).
    marker = "<br><br>"
    idx = back.find(marker)
    if idx == -1:
        return back + "<b>GRAMMAR & STRUCTURE:</b><br>" + grammar_html + "<br><br>"
    insert_at = idx + len(marker)
    block = "<b>GRAMMAR & STRUCTURE:</b><br>" + grammar_html + "<br><br> "
    return back[:insert_at] + block + back[insert_at:]


def main():
    if not os.path.isfile(THEME_22_PATH):
        print(f"File not found: {THEME_22_PATH}")
        return
    rows = []
    with open(THEME_22_PATH, "r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f, delimiter="\t", quotechar='"')
        for row in reader:
            if len(row) < 5:
                rows.append(row)
                continue
            front, english, back = (row[0] or "").strip(), (row[1] or "").strip(), row[2] or ""
            deck, tags = (row[3] or "").strip(), (row[4] or "").strip()
            is_connector = "[Conjunction]" in front or "[Adverb]" in front
            if is_connector and "GRAMMAR & STRUCTURE" not in back:
                head = headword_from_front(front)
                grammar = GRAMMAR_LOOKUP.get(head)
                if not grammar:
                    grammar = ADVERB_TEMPLATE
                back = inject_grammar_section(back, grammar)
                row = [front, english, back, deck, tags]
            rows.append(row)
    with open(THEME_22_PATH, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL)
        for row in rows:
            writer.writerow(row)
    print(f"Updated theme_22: {THEME_22_PATH}")


if __name__ == "__main__":
    main()
