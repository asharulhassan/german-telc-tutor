#!/usr/bin/env python3
"""
Remove erroneous pipe (|) from cards that are NOT [Verb].
Pipe is only for separable verbs (ab|lehnen). Conjunctions, adverbs, adjectives, etc. must not have it (e.g. aber not ab|er).
"""
import csv
import os

OUTPUT_DIR = "anki_output"


def fix_tsv(path):
    rows = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f, delimiter="\t", quotechar='"')
        for row in reader:
            if len(row) >= 3:
                front = (row[0] or "").strip()
                if "|" in front and "[Verb]" not in front:
                    row[0] = front.replace("|", "")
                    if len(row) >= 3:
                        row[2] = (row[2] or "").replace("|", "")
            rows.append(row)
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL)
        for row in rows:
            writer.writerow(row)
    return len(rows)


def main():
    if not os.path.isdir(OUTPUT_DIR):
        print(f"No directory {OUTPUT_DIR}")
        return
    fixed = 0
    for f in sorted(os.listdir(OUTPUT_DIR)):
        if not f.endswith(".tsv"):
            continue
        path = os.path.join(OUTPUT_DIR, f)
        try:
            n = fix_tsv(path)
            fixed += 1
            print(f"  {f}: {n} rows processed")
        except Exception as e:
            print(f"  {f}: skip ({e})")
    print(f"\nFixed pipes in {fixed} TSV files.")


if __name__ == "__main__":
    main()
