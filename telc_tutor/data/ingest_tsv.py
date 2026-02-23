"""Ingest theme TSVs from anki_generator/anki_output into the vector store."""
import csv
import re
import sys
from pathlib import Path
from typing import Optional

# Add parent so we can import telc_tutor
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from telc_tutor.config import ANKI_OUTPUT_DIR
from telc_tutor.store.vector_store import VectorStore
from telc_tutor.curriculum.levels import get_level_for_theme
from telc_tutor.curriculum.themes import get_theme_name


def strip_html(html: str) -> str:
    if not html:
        return ""
    text = re.sub(r"<br\s*/?>", " ", html, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:2000]


def theme_id_from_filename(name: str) -> Optional[int]:
    m = re.match(r"theme_(\d+)_", name, re.IGNORECASE)
    if m:
        return int(m.group(1))
    return None


def load_tsv(path: Path) -> list[tuple[str, str, str, int]]:
    """Returns list of (front, english, plain_text, theme_id)."""
    theme_id = theme_id_from_filename(path.name)
    if theme_id is None:
        return []
    rows = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f, delimiter="\t", quotechar='"')
        for row in reader:
            if len(row) < 3:
                continue
            front, english, back = row[0].strip(), row[1].strip(), row[2]
            plain = strip_html(back)
            text = f"{front} | {english}. {plain}"
            rows.append((front, english, text, theme_id))
    return rows


def run_ingest(anki_output_dir: Optional[Path] = None) -> int:
    anki_output_dir = anki_output_dir or ANKI_OUTPUT_DIR
    if not anki_output_dir.exists():
        print(f"Directory not found: {anki_output_dir}")
        return 0

    store = VectorStore()
    theme_files = sorted(anki_output_dir.glob("theme_*.tsv"))
    total = 0
    for path in theme_files:
        items = load_tsv(path)
        if not items:
            continue
        ids = []
        texts = []
        metadatas = []
        for i, (front, english, text, theme_id) in enumerate(items):
            chunk_id = f"{path.stem}_{i}"
            cefr = get_level_for_theme(theme_id)
            theme_name = get_theme_name(theme_id)
            ids.append(chunk_id)
            texts.append(text)
            metadatas.append({
                "theme_id": theme_id,
                "cefr": cefr,
                "source": path.name,
                "front": front[:200],
                "weak": 0,
            })
        store.add(ids, texts, metadatas)
        total += len(ids)
        print(f"  {path.name}: {len(ids)} chunks")
    print(f"Total ingested: {total} chunks")
    return total


if __name__ == "__main__":
    run_ingest()
