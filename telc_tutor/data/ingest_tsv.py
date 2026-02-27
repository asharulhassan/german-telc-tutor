"""Ingest theme TSVs, grammar reference, and grammar PDF into the vector store."""
import csv
import re
import sys
from pathlib import Path
from typing import List, Optional, Tuple

# Add parent so we can import telc_tutor
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from telc_tutor.config import ANKI_OUTPUT_DIR, DATA_DIR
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


def run_ingest_grammar(grammar_path: Optional[Path] = None) -> int:
    """Ingest grammar reference markdown into the vector store so RAG can retrieve real German grammar."""
    path = grammar_path or (DATA_DIR / "grammar_reference.md")
    if not path.exists():
        print(f"Grammar reference not found: {path}")
        return 0
    text = path.read_text(encoding="utf-8")
    sections = re.split(r"\n##\s+", text)
    if not sections:
        return 0
    # First section may be title only
    chunks = []
    for i, block in enumerate(sections):
        block = block.strip()
        if not block or len(block) < 20:
            continue
        # First line = heading, rest = content
        lines = block.split("\n", 1)
        heading = lines[0].strip()
        body = lines[1].strip() if len(lines) > 1 else ""
        content = f"{heading}. {body}" if body else heading
        content = re.sub(r"\s+", " ", content)[:3000]
        if content:
            chunks.append((f"grammar_ref_{i}", content, heading))
    if not chunks:
        return 0
    store = VectorStore()
    ids = []
    texts = []
    metadatas = []
    for c in chunks:
        for level in ("B1", "B2"):
            ids.append(f"{c[0]}_{level}")
            texts.append(c[1])
            metadatas.append({
                "source": "grammar_reference",
                "cefr": level,
                "front": c[2][:200],
                "theme_id": 0,
                "weak": 0,
            })
    store.add(ids, texts, metadatas)
    print(f"  grammar_reference.md: {len(chunks)} chunks (B1+B2)")
    return len(chunks)


def _clean_pdf_page_text(text: str) -> str:
    """Remove header/footer and junk so only grammar content remains."""
    if not text:
        return ""
    lines = text.split("\n")
    cleaned = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        # Skip page numbers only, watermarks, and common headers
        if re.match(r"^\d+$", line):
            continue
        if "Language Pantheon" in line or "LPLPLP" in line or "Contact No:" in line:
            continue
        if line.startswith("By ") and "Acharya" in line:
            continue
        if len(line) < 3 and line.isdigit():
            continue
        cleaned.append(line)
    text = "\n".join(cleaned)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _extract_text_from_pdf(pdf_path: Path) -> List[Tuple[int, str]]:
    """Extract text per page from a PDF. Returns list of (page_num_0based, text)."""
    try:
        import fitz
    except ImportError:
        print("  pymupdf not installed; run: pip install pymupdf")
        return []
    out = []
    doc = fitz.open(pdf_path)
    for i in range(len(doc)):
        page = doc[i]
        text = page.get_text()
        if text and text.strip():
            cleaned = _clean_pdf_page_text(text)
            if len(cleaned) > 100:  # Skip cover/empty pages
                out.append((i, cleaned))
    doc.close()
    return out


def _chunk_text(text: str, max_chars: int = 2800) -> List[str]:
    """Split text into chunks by paragraphs/sentences to stay under max_chars."""
    if len(text) <= max_chars:
        return [text] if text.strip() else []
    chunks = []
    current = []
    current_len = 0
    # Split by double newline first (paragraphs), then single
    for part in re.split(r"\n\s*\n", text):
        part = part.strip()
        if not part:
            continue
        if current_len + len(part) + 2 <= max_chars:
            current.append(part)
            current_len += len(part) + 2
        else:
            if current:
                chunks.append("\n\n".join(current))
            if len(part) > max_chars:
                # Split long paragraph by sentences
                for sent in re.split(r"(?<=[.!?])\s+", part):
                    if current_len + len(sent) + 1 <= max_chars:
                        current.append(sent)
                        current_len += len(sent) + 1
                    else:
                        if current:
                            chunks.append("\n\n".join(current))
                        current = [sent] if len(sent) <= max_chars else [sent[:max_chars]]
                        current_len = len(current[-1])
            else:
                current = [part]
                current_len = len(part)
    if current:
        chunks.append("\n\n".join(current))
    return chunks


def run_ingest_grammar_pdf(pdf_path: Optional[Path] = None) -> int:
    """Extract text from grammar PDF and ingest into the vector store. A1–C2 content for all levels."""
    if pdf_path is None:
        # Find first PDF in data dir that looks like grammar notes
        candidates = list(DATA_DIR.glob("*.pdf"))
        pdf_path = next((p for p in candidates if "grammar" in p.name.lower() or "Grammar" in p.name), None)
        if not pdf_path and candidates:
            pdf_path = candidates[0]
    if not pdf_path or not pdf_path.exists():
        print("  No grammar PDF found in data dir")
        return 0
    pages = _extract_text_from_pdf(pdf_path)
    if not pages:
        print(f"  No text extracted from {pdf_path.name}")
        return 0
    chunks = []
    chunk_id = 0
    for page_num, text in pages:
        for c in _chunk_text(re.sub(r"\s+", " ", text)):
            if len(c) < 50:
                continue
            front = c[:200].replace("\n", " ")
            chunks.append((f"grammar_pdf_{chunk_id}", c[:3000], front))
            chunk_id += 1
    if not chunks:
        return 0
    store = VectorStore()
    # Make available for B1, B2, C1 so grammar questions retrieve from it
    ids = []
    texts = []
    metadatas = []
    for c in chunks:
        for level in ("B1", "B2", "C1"):
            ids.append(f"{c[0]}_{level}")
            texts.append(c[1])
            metadatas.append({
                "source": "grammar_pdf",
                "cefr": level,
                "front": c[2][:200],
                "theme_id": 0,
                "weak": 0,
            })
    store.add(ids, texts, metadatas)
    print(f"  {pdf_path.name}: {len(chunks)} chunks (B1+B2+C1)")
    return len(chunks)


if __name__ == "__main__":
    run_ingest()
