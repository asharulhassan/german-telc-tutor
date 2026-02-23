# German Anki Card Generator

This script transforms the Goethe B1 word list into professional Anki CSV files organized by 25 themes (22 from Goethe list + Redemittel + New Words + Exam Ready).

## Setup

1. Install dependencies:
```bash
cd anki_generator
pip install -r requirements.txt
```

2. Make sure the input CSV file (`goethe-zertifikat-b1-wortliste.csv`) is in the parent directory (`../goethe-zertifikat-b1-wortliste.csv`).

## Usage

### Full Processing (all ~2886 words)
```bash
python generate_anki_cards.py
```

### Test Mode (first 5 words only)
```bash
python generate_anki_cards.py --test
```

The script will:
- Parse the Goethe B1 word list CSV
- Generate Anki cards using OpenAI GPT-4o-mini
- Organize cards into 24 theme-based TSV files (22 Goethe + Redemittel + New Words)
- Save output to `anki_output/` directory
- Save progress automatically (can resume if interrupted)

## Output

The script creates 24 TSV files (one per theme) in the `anki_output/` directory:
- `theme_01_Basics_&_Identification.tsv` … `theme_22_Exam_Connectors.tsv`
- `theme_23_Redemittel.tsv` (exam phrases; build with `python build_theme_23_24.py`)
- `theme_24_New_Words.tsv` (custom vocabulary; build with `python build_theme_23_24.py`)
- `theme_25_Exam_Ready.tsv` (one deck with all themes + extra Redemittel; build with `python build_exam_ready_deck.py`)

Each TSV file contains columns:
- **German_Front**: German headword (with preposition/reflexive if needed)
- **English_Word**: English translation
- **HTML_Back**: Complete HTML-formatted back content with:
  - English translation
  - Case requirements (Dativ, Akkusativ, etc.)
  - Verb conjugation tables (Präsens, Präteritum, Perfekt) for verbs
  - Noun articles and full plural forms
  - Adjective antonyms and comparatives
  - B1 exam-focused sentence with translation
- **Theme_Tag**: Theme identifier (e.g., "Theme_07_Work_&_Career")
- **Level_Tag**: A1-B1

## Features

- ✅ Comprehensive verb conjugation tables (Präsens, Präteritum, Perfekt)
- ✅ Case requirements for nouns and verbs
- ✅ Adjective information (antonyms, comparatives)
- ✅ Exam-focused B1 sentences with translations
- ✅ Theme-based organization (22 themes)
- ✅ Rate limiting to respect API limits
- ✅ Progress saving (can resume if interrupted)
- ✅ Error handling with retry logic

## Processing Time

With ~2886 words and a 0.5s delay between API calls:
- Estimated time: ~24 minutes (plus API processing time)
- The script saves progress every 10 entries
- You can stop and resume at any time

## Theme 25 (Exam Ready)

- **One deck with everything:** Run `python build_exam_ready_deck.py` to create `theme_25_Exam_Ready.tsv`. It merges all theme decks (01–24), deduplicates by front, and adds extra Redemittel for B2 email (request/complaint), debate, and planning. Use this for cramming before the exam.

## Theme 23 (Redemittel) & Theme 24 (New Words)

- **Redemittel** and **New Words** decks are built from `build_theme_23_24.py` (no API). Run: `python build_theme_23_24.py`
- **Redemittel**: exam phrases only. Reflexive verbs or misplaced phrases (e.g. "sich beschweren über", "mitteilen") go in **New Words**.
- **Verb tables**: Yellow background (#FFEB3B) is used only for **irregular** verbs (du and er/sie/es rows). Regular verbs use white (#FFFFFF) for all rows.

## Notes

- The script uses GPT-4o-mini for cost efficiency
- Each word is analyzed individually for accurate categorization
- Cards are automatically sorted into the most appropriate theme
- All output is in TSV format ready for Anki import

