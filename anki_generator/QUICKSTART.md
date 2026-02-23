# Quick Start Guide

## Step 1: Install Dependencies
```bash
cd anki_generator
pip install -r requirements.txt
```

## Step 2: Verify Setup
Make sure `goethe-zertifikat-b1-wortliste.csv` is in the parent directory:
```bash
ls ../goethe-zertifikat-b1-wortliste.csv
```

## Step 3: Test Run (Optional)
Test with 5 words first:
```bash
python generate_anki_cards.py --test
```

Check the output:
```bash
ls anki_output/
```

## Step 4: Full Run
Process all ~2886 words:
```bash
python generate_anki_cards.py
```

The script will:
- Process each word using OpenAI GPT-4o-mini
- Create 22 theme-based TSV files
- Save progress automatically (can resume if interrupted)
- Show progress and summary at the end

## Step 5: Import to Anki
1. Open Anki
2. File → Import
3. Select one of the theme TSV files
4. Choose "Tab-separated" format
5. Map fields: German_Front → Front, HTML_Back → Back
6. Import!

## Troubleshooting

**API Errors**: The script has retry logic. If it fails, just run it again - it will resume from where it left off.

**Progress**: Check `anki_output/progress.json` to see which entries have been processed.

**Rate Limits**: The script includes a 0.5s delay between requests. If you hit rate limits, the script will retry automatically.

