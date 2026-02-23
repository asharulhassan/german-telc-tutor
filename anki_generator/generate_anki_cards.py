#!/usr/bin/env python3
"""
German Anki Card Generator
Transforms Goethe B1 word list into professional Anki CSV files organized by theme.
"""

import csv
import os
import re
import time
import json
from collections import defaultdict
from openai import OpenAI
from typing import Dict, List, Tuple, Optional

# Initialize OpenAI client
API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
if not API_KEY:
    raise RuntimeError(
        "Missing OPENAI_API_KEY env var. "
        "Set it in your shell or a .env file before running the generator."
    )
client = OpenAI(api_key=API_KEY)

# Theme mapping (25 themes)
THEMES = {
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
    25: "Exam Ready"
}

# Theme categories
THEME_CATEGORIES = {
    "Foundation": [1, 2, 3],
    "Social": [4, 5, 6],
    "Life & Systems": [7, 8, 9, 10, 11],
    "Environment": [12, 13],
    "Travel": [14, 15],
    "Culture": [16, 17, 18],
    "Abstract": [19, 20, 21],
    "The Glue": [22],
    "Exam & Custom": [23, 24, 25]
}


def parse_csv_file(filepath: str) -> List[Tuple[str, str]]:
    """Parse the Goethe B1 CSV file and extract word-sentence pairs."""
    entries = []
    
    with open(filepath, 'r', encoding='utf-8') as f:
        # Skip the header line
        next(f)
        
        # Use csv.reader to properly handle quoted fields with newlines
        reader = csv.reader(f, quotechar='"', delimiter=',', quoting=csv.QUOTE_ALL, skipinitialspace=True)
        
        for row in reader:
            if len(row) >= 2:
                word = row[0].strip()
                sentences = row[1].strip() if len(row) > 1 else ""
                entries.append((word, sentences))
            elif len(row) == 1:
                # Some entries might only have a word
                entries.append((row[0].strip(), ""))
    
    return entries


def create_prompt(german_word: str, example_sentences: str) -> str:
    """Create the prompt for OpenAI API."""
    prompt = f"""Act as a Senior German Philologist. Analyze this German word/phrase and create a comprehensive Anki card.

GERMAN WORD/PHRASE: {german_word}
EXAMPLE SENTENCES: {example_sentences}

IMPORTANT: 
- For VERBS: Carefully analyze the EXAMPLE SENTENCES and the verb itself. If a verb can be used with MULTIPLE different prepositions meaning DIFFERENT things, it has alternative meanings. For example:
  * "ankommen" can mean "arrive (in + Akk)" AND "depend on (auf + Akk)" - these are TWO different meanings → include ALTERNATIVE MEANINGS section
  * "abbiegen" can mean "turn towards (nach + Dat)" AND "turn into (in + Akk)" - these are TWO different meanings → include ALTERNATIVE MEANINGS section
  * "abfahren" can mean "depart from (von + Dat)" AND "depart to (nach + Dat)" - if both exist, include ALTERNATIVE MEANINGS section
  * "sich anmelden" can be used with "für", "bei", "zu" - if multiple prepositions exist, include ALL of them in ALTERNATIVE MEANINGS section
  If a verb only has ONE meaning with ONE preposition, show it in the PREPOSITION section (section 4), NOT in ALTERNATIVE MEANINGS.
- For PREPOSITIONS (like "ab", "an", "von", "mit"): These are NOT verbs. They may have different uses with different cases (e.g., "an + Akk" = "to/at", "an + Dat" = "at/on"). However, DO NOT combine prepositions with other prepositions (e.g., do NOT write "an + für" or "an + durch" - these are incorrect and nonsensical). For prepositions, list different uses/cases directly under ENGLISH TRANSLATION, NOT in ALTERNATIVE MEANINGS section. Prepositions do NOT have verb conjugation tables - do NOT include VERB TABLES section for prepositions. After English translation, go directly to EXAM-FOCUSED SENTENCE.

Create an Anki card with the following structure:

### FRONT OF CARD:
- Show the German Headword (NO article for nouns)
- For nouns: Show ONLY the word without article (e.g., "Abfahrt" NOT "die Abfahrt")
- Pipe symbol (|): Use ONLY for separable VERBS (trennbare Verben), e.g. "ab|biegen [Verb]". It shows where the verb splits (ich biege ab). NEVER use the pipe for Conjunction, Adverb, Adjective, Noun, or Preposition (e.g. write "aber [Conjunction]" not "ab|er"; "andererseits [Adverb]" not "an|dererseits").
- For non-separable verbs: Show normally (e.g., "kommen", "gehen")
- Add word type in brackets at the end: [Noun], [Verb], [Adjective], [Preposition], [Conjunction], etc.
- CRITICAL: Check the EXAMPLE SENTENCES. If they show "sich" with the verb (e.g., "sich anmelden"), the verb is reflexive and you MUST include "sich" on the front (e.g., "sich anmelden [Verb]").
- If the verb requires a specific preposition and has ONLY ONE meaning with that preposition (e.g., "abhängen von", "warten auf"), include the preposition on the front (e.g., "abhängen von [Verb]" or "warten auf [Verb]"). The English translation should be for the entire combo (e.g., "abhängen von" = "depend on", not just "abhängen").
- If the verb has MULTIPLE meanings with DIFFERENT prepositions, do NOT include preposition on front - show it in ALTERNATIVE MEANINGS section instead.
- Example: "Abfahrt [Noun]" or "ab|biegen [Verb]" or "sich anmelden [Verb]" or "abhängen von [Verb]" or "warten auf [Verb]"

### BACK OF CARD (HTML format):
Structure the back with clean HTML using these sections:

1. <b>ENGLISH TRANSLATION:</b> [Main English meaning(s)]<br><br>

2. FOR VERBS ONLY: <b>CASE REQUIREMENT:</b> [Provide ONLY the grammatical case of the base verb, e.g., "+ Dativ", "+ Akkusativ", "+ Genitiv". Do NOT include preposition information here]<br><br>

3. FOR NOUNS ONLY: <b>Article:</b> [FULL form with article and word, e.g., "die Abfahrt" NOT just "die"]<br>
   <b>Plural:</b> [FULL form with article and plural word, e.g., "die Abfahrten" NOT just "Abfahrten"]<br><br>

4. <b>ALTERNATIVE MEANINGS WITH PREPOSITIONS:</b><br><br>
   [CRITICAL RULES:
   - ONLY for VERBS. If the word type is [Preposition], [Noun], [Adjective], or anything other than [Verb], DO NOT include this section at all.
   - For PREPOSITIONS (like "ab", "an", "von", "mit"): These are NOT verbs. They may have different uses/meanings with different cases (e.g., "an + Akk" vs "an + Dat"), but DO NOT combine them with other prepositions (e.g., do NOT write "an + für" or "an + durch" - these are incorrect). For prepositions, list different uses directly under ENGLISH TRANSLATION, not in this section. Prepositions do NOT have verb conjugation tables.
   - Use this section ONLY if the word is a VERB and has MULTIPLE DIFFERENT meanings with DIFFERENT prepositions. This applies to ALL verbs including reflexive verbs. 
   - Examples:
     * "ankommen" can mean "arrive (in + Akk)" AND "depend on (auf + Akk)" - TWO different meanings → use ALTERNATIVE MEANINGS section
     * "sich anmelden" can be used with "für", "bei", "zu" - multiple prepositions → use ALTERNATIVE MEANINGS section, show ALL prepositions
     * "abhängen" always means "depend on" and always uses "von" - ONE meaning with ONE preposition → include "von" on the FRONT card (e.g., "abhängen von [Verb]") and translate the entire combo, do NOT use this ALTERNATIVE MEANINGS section
   - If the verb has only ONE meaning with ONE preposition, include the preposition on the FRONT card and translate the entire combo - do NOT use this ALTERNATIVE MEANINGS section. 
   
   For EACH alternative meaning, use this EXACT format:
   <b>verb + preposition (Case):</b> [meaning/translation]<br>
   [German example sentence]<br>
   <i>[English translation of the sentence]</i><br><br>
   
   Example:
   <b>an|kommen + in (Akk):</b> to arrive in<br>
   Wann kommt der Zug in Hamburg an?<br>
   <i>When does the train arrive in Hamburg?</i><br><br>
   <b>an|kommen + auf (Akk):</b> to depend on<br>
   Bei dem Spiel kommt es darauf an, schneller zu laufen.<br>
   <i>In the game, it depends on running faster.</i><br><br>
   
   IMPORTANT: If the word has only ONE meaning (even if it uses a preposition), DO NOT include this section. Only include if there are MULTIPLE different meanings with DIFFERENT prepositions. If no alternative meanings exist, DO NOT include this section at all - skip it completely]<br><br>

5. FOR CONJUNCTIONS AND CONNECTOR ADVERBS (Theme 22 / [Conjunction] / connector [Adverb]):
   <b>GRAMMAR & STRUCTURE:</b><br>
   - <b>Hauptsatz or Nebensatz?</b> Does this connector introduce a main clause (Hauptsatz) or a subordinate clause (Nebensatz)? If it can do both, say when each applies.<br>
   - <b>Verb position:</b> In Hauptsatz the conjugated verb is in position 2 (V2). In Nebensatz (after dass, weil, obwohl, damit, etc.) the conjugated verb goes to the end. State where the verb goes for this connector.<br>
   - <b>Subject position:</b> Where does the subject typically sit (e.g. after connector in Hauptsatz, or after comma in Nebensatz)?<br>
   - <b>Use case:</b> When do we use this connector (e.g. reason, contrast, condition, result)? One short sentence.<br><br>

6. FOR ADJECTIVES (only if adjective):
   <b>Adjective Information:</b><br>
   - Antonym: [opposite]<br>
   - Comparatives: [irregular forms if applicable, e.g., gut/besser]<br>
   - Superlative: [superlative form if applicable, e.g., am besten]<br><br>

7. VERB TABLES (ONLY for verbs - do NOT include for prepositions, nouns, or adjectives):
   <b>Conjugation:</b><br><br>
   <table style="border-collapse: collapse; width: 100%; margin: 10px 0; border: 2px solid #000;">
   <tr style="background-color: #4A90E2;"><th style="padding: 8px; border: 2px solid #000; color: white;">Person</th><th style="padding: 8px; border: 2px solid #000; color: white;">Präsens</th><th style="padding: 8px; border: 2px solid #000; color: white;">Präteritum</th></tr>
   <tr style="background-color: #FFFFFF;"><td style="padding: 8px; border: 2px solid #000; color: #000;">ich</td><td style="padding: 8px; border: 2px solid #000; color: #000;">[Präsens conjugation]</td><td style="padding: 8px; border: 2px solid #000; color: #000;">[Präteritum conjugation]</td></tr>
   <tr style="background-color: [USE #FFEB3B if irregular, #FFFFFF if regular];"><td style="padding: 8px; border: 2px solid #000; color: #000;">du</td><td style="padding: 8px; border: 2px solid #000; color: #000;">[Präsens conjugation]</td><td style="padding: 8px; border: 2px solid #000; color: #000;">[Präteritum conjugation]</td></tr>
   <tr style="background-color: [USE #FFEB3B if irregular, #FFFFFF if regular];"><td style="padding: 8px; border: 2px solid #000; color: #000;">er/sie/es</td><td style="padding: 8px; border: 2px solid #000; color: #000;">[Präsens conjugation]</td><td style="padding: 8px; border: 2px solid #000; color: #000;">[Präteritum conjugation]</td></tr>
   <tr style="background-color: #FFFFFF;"><td style="padding: 8px; border: 2px solid #000; color: #000;">wir</td><td style="padding: 8px; border: 2px solid #000; color: #000;">[Präsens conjugation]</td><td style="padding: 8px; border: 2px solid #000; color: #000;">[Präteritum conjugation]</td></tr>
   <tr style="background-color: #FFFFFF;"><td style="padding: 8px; border: 2px solid #000; color: #000;">ihr</td><td style="padding: 8px; border: 2px solid #000; color: #000;">[Präsens conjugation]</td><td style="padding: 8px; border: 2px solid #000; color: #000;">[Präteritum conjugation]</td></tr>
   <tr style="background-color: #FFFFFF;"><td style="padding: 8px; border: 2px solid #000; color: #000;">sie/Sie</td><td style="padding: 8px; border: 2px solid #000; color: #000;">[Präsens conjugation]</td><td style="padding: 8px; border: 2px solid #000; color: #000;">[Präteritum conjugation]</td></tr>
   </table><br>
   CRITICAL STYLING RULES:
   - All table borders: black (#000)
   - Header row: blue background (#4A90E2), white text
   - All other rows: white background (#FFFFFF), black text (#000)
   - EXCEPTION: For irregular verbs ONLY, use yellow background (#FFEB3B) for du and er/sie/es rows (these are the rows that change for irregular verbs)
   - For regular verbs, ALL rows (including du and er/sie/es) use white background (#FFFFFF)
   
   <b>Perfekt:</b> [Partizip II + auxiliary, e.g., "ist gegangen" or "hat gemacht"]<br><br>

6. <b>EXAM-FOCUSED SENTENCE:</b> [For verbs: MUST come AFTER the verb table with a line break before it. For nouns: after Article/Plural. For prepositions: after alternative meanings, NO verb tables]<br>
   [ONE high-utility B1 exam sentence in German]<br>
   <i>[English translation of the sentence]</i><br><br>
   CRITICAL for verbs with ALTERNATIVE MEANINGS WITH PREPOSITIONS: The EXAM-FOCUSED SENTENCE (this one, after the Conjugation/Perfekt) MUST use the verb with one of the prepositions from that section. For example, if you listed "ändern + an (Dat)" and "ändern + in (Akk)", the sentence must contain "ändern an" or "ändern in" in use (e.g. "Ich möchte etwas an meinem Lebensstil ändern"), NOT a sentence that only uses the base verb without any of those prepositions (e.g. do NOT use "Ich habe meine Meinung geändert" as the only exam sentence here). One sentence that clearly demonstrates one of the preposition uses.<br><br>

IMPORTANT: Use clean HTML only. Use <b> for bold, <i> for italic, <br> for line breaks, <table> for verb conjugations. 
Do NOT use markdown code fences (```html or ```). Provide pure HTML only.

Now, analyze the word and provide:
1. The front of the card (German headword in normal form - NO pipe symbols, include preposition/reflexive if needed)
2. The back of the card (complete HTML formatted content - NO MARKDOWN CODE FENCES, just pure HTML)
3. The theme number (1-24) that best fits this word based on these categories:
   - 1. Basics & Identification (Personal details, alphabet, numbers, colors, nationalities)
   - 2. Daily Objects & Activities (Toothpaste, keys, cleaning, waking up, daily routine)
   - 3. Time & Calendar (Days, months, seasons, "last week," "in two hours")
   - 4. Family & Relationships (Relatives, friends, neighbors, marriage, conflict)
   - 5. Feelings & Character (Emotions, personality traits)
   - 6. Communication & Socializing (Invitations, parties, small talk, phone calls)
   - 7. Work & Career (Job types, office, boss, salary, unemployment)
   - 8. Education & School (University, exams, school subjects, lifelong learning)
   - 9. Health & Body (Body parts, sickness, pharmacy, fitness, appointments)
   - 10. Housing & Living (Renting, furniture, neighbors, moving house)
   - 11. Money & Banking (Account, credit card, insurance, taxes, prices)
   - 12. Nature & Animals (Landscape, weather, pets, wildlife)
   - 13. Environment & Climate (Recycling, pollution, global warming)
   - 14. Travel & Tourism (Booking, hotels, sightseeing, luggage, passport)
   - 15. Transport & Traffic (Train station, airport, car, bike, accidents, delays, departure/Abfahrt, arrival/Ankunft, traffic lights/Ampel, driving, vehicles, turning/abbiegen, traffic-related words)
   - 16. Food & Drink (Grocery shopping, cooking, restaurants, diets)
   - 17. Media & Technology (Internet, TV, smartphones, AI, news)
   - 18. Leisure & Hobbies (Sports, cinema, theater, music, clubs)
   - 19. Society & Politics (Rules, laws, voting, tradition, history)
   - 20. Measurements & Shapes (Weight, length, size, square, round, heavy/light)
   - 21. Adjectives & Qualities (Opposites, states like broken, new, useful)
   - 22. Exam Connectors (Vital connectors like "Obwohl," "trotzdem," opinion phrases)
   - 23. Redemittel (Exam phrases, fixed expressions for letters/complaints, e.g. "Mit freundlichen Grüßen")
   - 24. New Words (Custom vocabulary you add over time)

Respond in this exact format:
FRONT: [German headword - for separable verbs use pipe symbol: "ab|biegen", for nouns remove article, include preposition/reflexive if needed, add word type in brackets like [Verb] or [Noun]]
BACK: [Complete HTML formatted back content - NO MARKDOWN CODE FENCES, just pure HTML with CSS styling]
THEME: [Theme number 1-24]
ENGLISH: [English translation for the English_Word column]

Remember: 
- Front: For nouns, show ONLY the word without article (e.g., "Abfahrt [Noun]"). For separable verbs ONLY, use pipe: "ab|biegen [Verb]". Never use pipe for Conjunction/Adverb/Adjective/Noun/Preposition (e.g. "aber [Conjunction]", not "ab|er"). Always add word type in brackets.
- Structure for NOUNS: ENGLISH TRANSLATION → Article (FULL form: "die Abfahrt" NOT just "die") → Plural (FULL form: "die Abfahrten" NOT just "Abfahrten") → EXAM-FOCUSED SENTENCE. NO CASE REQUIREMENT for nouns.
- Structure for VERBS: ENGLISH TRANSLATION (if verb has one preposition, translate the entire combo, e.g., "abhängen von" = "depend on") → CASE REQUIREMENT → ALTERNATIVE MEANINGS WITH PREPOSITIONS (ONLY if verb has MULTIPLE meanings with DIFFERENT prepositions, e.g., "ankommen" with "in" and "auf") → VERB TABLES (ALL verbs including reflexive) → EXAM-FOCUSED SENTENCE (MUST have line break before it, after verb table). For verbs with ALTERNATIVE MEANINGS: the EXAM-FOCUSED SENTENCE after the table MUST use the verb with one of those prepositions (e.g. "ändern an" or "ändern in"), not a sentence that ignores them.
- CRITICAL: If verb has ONE meaning with ONE preposition (e.g., "abhängen von"), include the preposition on the FRONT card as "verb + prep [Verb]" (e.g. "abhängen + von [Verb]") and translate the entire combo - do NOT use ALTERNATIVE MEANINGS section.
- If verb has MULTIPLE meanings with DIFFERENT prepositions (e.g., "ankommen" = "arrive in" OR "depend on auf"), use ALTERNATIVE MEANINGS section. The FRONT for the main card can stay as "verb [Verb]" (the Exam deck will split into separate cards each with "verb + prep [Verb]").
- Structure for CONJUNCTIONS and connector ADVERBS (Theme 22): ENGLISH TRANSLATION → GRAMMAR & STRUCTURE (Hauptsatz/Nebensatz, verb position, subject position, use case) → EXAM-FOCUSED SENTENCE. Always include the grammar section so the learner knows clause type and word order.
- Structure for ADJECTIVES: ENGLISH TRANSLATION → Adjective Information (Antonym, Comparatives, Superlative - NO "Requires case endings" line, NO Article/Plural, NO CASE REQUIREMENT) → EXAM-FOCUSED SENTENCE
- Alternative meanings: Only include if the word has MULTIPLE meanings with DIFFERENT prepositions. For example, if "abbiegen" means "turn towards (nach)" AND "turn into (in)", include both. If it only has one meaning, DO NOT include this section at all.
- Format: <b>ab|biegen + nach (Dativ):</b> then sentence, then translation, then line break
- Verb tables: Use ONE table with 3 columns: Person | Präsens | Präteritum. Header background blue (#4A90E2) with white text. Table borders: 2px solid #000 (black). All rows white (#FFFFFF) with black text (#000), EXCEPT du and er/sie/es rows use yellow (#FFEB3B) ONLY for irregular verbs.
- Theme categorization: Theme 15 (Transport & Traffic) includes ALL words related to transportation, traffic, vehicles, driving, trains, buses, airports, train stations, departure (Abfahrt), arrival (Ankunft), traffic lights (Ampel), turning (abbiegen), etc. Words about waste (Abfall) go to Theme 13. Words about general travel/tourism go to Theme 14, but transport-specific words (Abfahrt, Ankunft, Ampel) go to Theme 15.
- Use CSS styling in tables - do NOT use border/cellpadding/cellspacing attributes
- The BACK field must be pure HTML, not wrapped in markdown code blocks."""
    
    return prompt


def call_openai_api(prompt: str, max_retries: int = 3) -> Optional[str]:
    """Call OpenAI API with retry logic."""
    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a Senior German Philologist and language expert. Provide accurate, detailed German language information."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=2000
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"  Error on attempt {attempt + 1}: {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # Exponential backoff
            else:
                return None
    return None


def parse_api_response(response: str) -> Dict[str, str]:
    """Parse the API response into structured data."""
    result = {
        "front": "",
        "back": "",
        "theme": "",
        "english": ""
    }
    
    # Extract FRONT - more flexible pattern
    front_patterns = [
        r'FRONT:\s*(.+?)(?=\n\s*BACK:)',
        r'FRONT:\s*(.+?)(?=\n\s*THEME:)',
        r'FRONT:\s*(.+?)(?=\n\s*ENGLISH:)',
        r'FRONT:\s*(.+?)(?=\n\n)',
    ]
    for pattern in front_patterns:
        front_match = re.search(pattern, response, re.DOTALL | re.IGNORECASE)
        if front_match:
            result["front"] = front_match.group(1).strip()
            break
    # Remove pipe from front (and back) when card is NOT a verb - pipe is only for separable verbs
    if result.get("front") and "[Verb]" not in result["front"] and "|" in result["front"]:
        result["front"] = result["front"].replace("|", "")
        if result.get("back"):
            result["back"] = result["back"].replace("|", "")
    
    # Extract BACK - more flexible pattern
    back_patterns = [
        r'BACK:\s*(.+?)(?=\n\s*THEME:)',
        r'BACK:\s*(.+?)(?=\n\s*ENGLISH:)',
        r'BACK:\s*(.+?)(?=\n\n\s*THEME:)',
    ]
    for pattern in back_patterns:
        back_match = re.search(pattern, response, re.DOTALL | re.IGNORECASE)
        if back_match:
            back_content = back_match.group(1).strip()
            # Strip markdown code fences if present (common mistake)
            back_content = re.sub(r'^```html\s*', '', back_content, flags=re.MULTILINE)
            back_content = re.sub(r'^```\s*', '', back_content, flags=re.MULTILINE)
            back_content = re.sub(r'\s*```$', '', back_content, flags=re.MULTILINE)
            back_content = re.sub(r'```html', '', back_content)
            back_content = re.sub(r'```', '', back_content)
            result["back"] = back_content.strip()
            break
    
    # Extract THEME
    theme_patterns = [
        r'THEME:\s*(\d+)',
        r'Theme:\s*(\d+)',
        r'theme:\s*(\d+)',
    ]
    for pattern in theme_patterns:
        theme_match = re.search(pattern, response)
        if theme_match:
            result["theme"] = theme_match.group(1)
            break
    
    # Extract ENGLISH
    english_patterns = [
        r'ENGLISH:\s*(.+?)(?:\n\n|$)',
        r'English:\s*(.+?)(?:\n\n|$)',
        r'english:\s*(.+?)(?:\n\n|$)',
    ]
    for pattern in english_patterns:
        english_match = re.search(pattern, response, re.DOTALL | re.IGNORECASE)
        if english_match:
            result["english"] = english_match.group(1).strip()
            break
    
    return result


def save_progress(progress_file: str, processed_indices: set):
    """Save progress to resume later if needed."""
    with open(progress_file, 'w') as f:
        json.dump(list(processed_indices), f)


def load_progress(progress_file: str) -> set:
    """Load progress to resume from where we left off."""
    if os.path.exists(progress_file):
        with open(progress_file, 'r') as f:
            return set(json.load(f))
    return set()


def generate_anki_cards(input_file: str, output_dir: str, resume: bool = True, limit: Optional[int] = None):
    """Main function to generate Anki cards."""
    print("Parsing CSV file...")
    entries = parse_csv_file(input_file)
    if limit:
        entries = entries[:limit]
        print(f"🧪 TEST MODE: Limited to {limit} entries")
    print(f"Found {len(entries)} entries")
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Progress tracking
    progress_file = os.path.join(output_dir, "progress.json")
    processed_indices = load_progress(progress_file) if resume else set()
    
    # Initialize theme files
    theme_files = {}
    theme_writers = {}
    theme_counts = defaultdict(int)  # Track cards per theme
    
    for theme_num in range(1, 25):
        theme_name = THEMES[theme_num].replace(" & ", "_").replace(" ", "_")
        filename = os.path.join(output_dir, f"theme_{theme_num:02d}_{theme_name}.tsv")
        # Append mode if resuming, write mode if starting fresh
        mode = 'a' if resume and os.path.exists(filename) else 'w'
        theme_files[theme_num] = open(filename, mode, encoding='utf-8', newline='')
        theme_writers[theme_num] = csv.writer(theme_files[theme_num], delimiter='\t', quoting=csv.QUOTE_MINIMAL)
        # Write header only if new file - but Anki will import it, so we'll skip it during import
        # Actually, let's not write header - Anki can work without it if field names match
        # if mode == 'w':
        #     theme_writers[theme_num].writerow(["German_Front", "English_Word", "HTML_Back", "Theme_Tag", "Level_Tag"])
    
    # Process each entry
    processed = 0
    failed = 0
    total_entries = len(entries)
    
    for idx, (german_word, example_sentences) in enumerate(entries, 1):
        # Skip if already processed
        if idx - 1 in processed_indices:
            processed += 1
            print(f"[{processed}/{total_entries}] ✅ Skipping (already processed): {german_word[:50]}...")
            continue
        
        # Live progress counter
        print(f"\n[{processed + 1}/{total_entries}] 🔄 Processing: {german_word[:50]}...")
        
        # Create prompt
        prompt = create_prompt(german_word, example_sentences)
        
        # Call API
        response = call_openai_api(prompt)
        
        if not response:
            print(f"  ❌ Failed to get response")
            failed += 1
            processed += 1
            # Save progress even on failure
            processed_indices.add(idx - 1)
            save_progress(progress_file, processed_indices)
            continue
        
        # Parse response
        parsed = parse_api_response(response)
        
        if not parsed["front"] or not parsed["back"]:
            print(f"  ⚠️  Incomplete response, trying to extract manually...")
            # Fallback: use original word as front, response as back
            parsed["front"] = german_word.split(',')[0].strip().strip('"')
            parsed["back"] = response
            parsed["english"] = "See card back"
            parsed["theme"] = "1"  # Default theme
        
        # Clean and format HTML - ensure it's properly formatted for TSV
        html_back = parsed["back"]
        
        # Post-processing: Remove any PREPOSITION section (we don't use it anymore - prepositions go on front card)
        html_back = re.sub(r'<b>PREPOSITION:</b>[^<]*<br><br>\s*', '', html_back, flags=re.IGNORECASE)
        html_back = re.sub(r'<b>PREPOSITION:</b>\s*None<br><br>\s*', '', html_back, flags=re.IGNORECASE)
        
        # Post-processing: Remove conjugation table and Perfekt from prepositions
        if "[Preposition]" in parsed["front"]:
            # Remove verb tables section
            html_back = re.sub(r'<b>Conjugation:</b>.*?<b>Perfekt:</b>[^<]*<br><br>\s*', '', html_back, flags=re.DOTALL | re.IGNORECASE)
            html_back = re.sub(r'<b>VERB TABLES:</b>.*?<b>Perfekt:</b>[^<]*<br><br>\s*', '', html_back, flags=re.DOTALL | re.IGNORECASE)
            # Remove ALTERNATIVE MEANINGS section for prepositions completely (they should list uses under ENGLISH TRANSLATION)
            html_back = re.sub(r'<b>ALTERNATIVE MEANINGS WITH PREPOSITIONS:</b>.*?(?=<b>EXAM-FOCUSED SENTENCE:|$)', '', html_back, flags=re.DOTALL | re.IGNORECASE)
            # Remove any incorrect combinations like "an + für" or "an + durch" - these are nonsensical
            # Remove ALL instances of preposition + other preposition patterns
            html_back = re.sub(r'<b>[a-z]+\s*\+\s*(für|durch|um|mit|über|bei|von|zu|nach|auf|aus|in|an|vor|hinter|unter|neben|zwischen)\s*\([^)]+\):</b>.*?<br><br>', '', html_back, flags=re.IGNORECASE)
            # Also remove any repeated patterns (in case GPT created loops)
            # Find and keep only valid case patterns (Akk, Dat, Gen) - remove everything else
            # For prepositions, valid patterns are: "preposition + Akk", "preposition + Dat", "preposition + Gen"
            # Extract valid patterns and rebuild
            valid_patterns = re.findall(r'<b>([a-z]+)\s*\+\s*(Akk|Dat|Gen):</b>.*?<br><br>', html_back, re.IGNORECASE)
            if valid_patterns:
                # Rebuild with only valid patterns (but this is complex, so let's just remove invalid ones)
                pass
            # Remove all invalid combinations (preposition + preposition)
            common_prepositions = r'(für|durch|um|mit|über|bei|von|zu|nach|auf|aus|in|an|vor|hinter|unter|neben|zwischen|gegen|ohne|seit|trotz|während|wegen)'
            html_back = re.sub(r'<b>[a-z]+\s*\+\s*' + common_prepositions + r'\s*\([^)]+\):</b>.*?<br><br>', '', html_back, flags=re.IGNORECASE)
        
        # Post-processing: Remove duplicate ALTERNATIVE MEANINGS sections (in case GPT repeats them)
        alt_meanings_count = html_back.count("<b>ALTERNATIVE MEANINGS WITH PREPOSITIONS:</b>")
        if alt_meanings_count > 1:
            # Find first occurrence and extract it
            first_pos = html_back.find("<b>ALTERNATIVE MEANINGS WITH PREPOSITIONS:</b>")
            # Find where first section ends (before next major section)
            next_section_match = re.search(
                r'<b>(?:EXAM-FOCUSED SENTENCE|Conjugation|VERB TABLES|Adjective Information|Perfekt):</b>',
                html_back[first_pos + 50:],
                re.IGNORECASE
            )
            if next_section_match:
                first_section_end = first_pos + 50 + next_section_match.start()
            else:
                # If no next section found, find end by looking for pattern
                temp_match = re.search(r'<br><br>\s*(?:<b>(?:EXAM-FOCUSED|Conjugation|VERB TABLES|Adjective|Perfekt):)', html_back[first_pos:], re.IGNORECASE)
                if temp_match:
                    first_section_end = first_pos + temp_match.start() + 8
                else:
                    first_section_end = len(html_back)
            
            # Extract first section
            first_section = html_back[first_pos:first_section_end]
            
            # Remove ALL occurrences
            html_back = re.sub(
                r'<b>ALTERNATIVE MEANINGS WITH PREPOSITIONS:</b>.*?(?=<b>(?:EXAM-FOCUSED SENTENCE|Conjugation|VERB TABLES|Adjective Information|Perfekt):|$)',
                '',
                html_back,
                flags=re.DOTALL | re.IGNORECASE
            )
            
            # Re-insert first section at correct position (after CASE REQUIREMENT for verbs)
            if "[Verb]" in parsed["front"]:
                case_req_match = re.search(r'<b>CASE REQUIREMENT:</b>[^<]*<br><br>', html_back)
                if case_req_match:
                    insert_pos = case_req_match.end()
                    html_back = html_back[:insert_pos] + ' ' + first_section + ' ' + html_back[insert_pos:]
        
        # Post-processing: Fix order for verbs - Exam sentence should come AFTER verb tables
        # If we see EXAM-FOCUSED SENTENCE before Conjugation/VERB TABLES, move it after
        if "[Verb]" in parsed["front"] and "<b>EXAM-FOCUSED SENTENCE:</b>" in html_back and "<b>Conjugation:</b>" in html_back:
            # Check if exam sentence comes before conjugation
            exam_pos = html_back.find("<b>EXAM-FOCUSED SENTENCE:</b>")
            conj_pos = html_back.find("<b>Conjugation:</b>")
            if exam_pos < conj_pos:
                # Extract exam sentence section
                exam_section = re.search(r'<b>EXAM-FOCUSED SENTENCE:</b>.*?(?=<b>Conjugation:|$)', html_back, re.DOTALL)
                if exam_section:
                    exam_text = exam_section.group(0)
                    # Remove it from current position
                    html_back = html_back.replace(exam_text, '', 1)
                    # Add it after Perfekt
                    perfekt_match = re.search(r'<b>Perfekt:</b>[^<]*<br><br>', html_back)
                    if perfekt_match:
                        insert_pos = perfekt_match.end()
                        html_back = html_back[:insert_pos] + ' ' + exam_text + html_back[insert_pos:]
        
        # Remove any actual newlines and normalize whitespace
        # Keep <br> tags but remove literal newlines
        html_back = html_back.replace('\n', ' ').replace('\r', ' ')
        html_back = re.sub(r'\s+', ' ', html_back)  # Collapse multiple spaces to single space
        html_back = html_back.strip()
        
        # Clean front - simple: remove HTML, remove articles, add pipe for separable verbs
        front_clean = parsed["front"]
        front_clean = re.sub(r'<[^>]+>', '', front_clean)  # Remove all HTML
        front_clean = re.sub(r'^(der|die|das)\s+', '', front_clean, flags=re.IGNORECASE)  # Remove articles
        
        # Check if separable verb and add pipe if missing
        separable_prefixes = ['ab', 'an', 'auf', 'aus', 'ein', 'mit', 'nach', 'vor', 'zu', 'zurück', 'weg', 'hin', 'her']
        original_word_lower = german_word.lower().split(',')[0].strip().strip('"')
        has_separable_prefix = any(original_word_lower.startswith(prefix) and len(original_word_lower) > len(prefix) for prefix in separable_prefixes)
        
        # Remove duplicate pipes first
        front_clean = re.sub(r'\|+', '|', front_clean)  # Replace multiple pipes with single
        
        if has_separable_prefix and '|' not in front_clean:
            word_type_match = re.search(r'(\s*\[.*?\])$', front_clean)
            word_part = front_clean[:word_type_match.start()] if word_type_match else front_clean
            suffix = word_type_match.group(1) if word_type_match else ''
            for prefix in separable_prefixes:
                if word_part.lower().startswith(prefix) and len(word_part) > len(prefix):
                    word_part = word_part[:len(prefix)] + '|' + word_part[len(prefix):]
                    break
            front_clean = word_part + suffix
        
        # Determine theme
        try:
            theme_num = int(parsed["theme"])
            if theme_num < 1 or theme_num > 22:
                theme_num = 1
        except (ValueError, TypeError):
            theme_num = 1
        
        theme_tag = f"Theme_{theme_num:02d}_{THEMES[theme_num]}"
        level_tag = "A1-B1"
        
        def escape_tsv_field(field, force_quote=False):
            field = str(field)
            field = field.replace('\t', ' ').replace('\n', ' ').replace('\r', ' ')
            if force_quote or '\t' in str(field) or '\n' in str(field):
                field = '"' + field.replace('"', '""') + '"'
            return field
        
        html_clean = html_back.replace('\t', ' ').replace('\n', ' ').replace('\r', ' ')
        
        front_escaped = escape_tsv_field(front_clean)
        english_escaped = escape_tsv_field(parsed["english"])
        theme_escaped = escape_tsv_field(theme_tag)
        level_escaped = escape_tsv_field(level_tag)
        
        # Write HTML field with quotes only if it contains tabs, otherwise unquoted
        if '\t' in html_clean:
            html_escaped = '"' + html_clean.replace('"', '""') + '"'
        else:
            html_escaped = html_clean
        
        theme_files[theme_num].write(f"{front_escaped}\t{english_escaped}\t{html_escaped}\t{theme_escaped}\t{level_escaped}\n")
        
        theme_counts[theme_num] += 1
        processed += 1
        processed_indices.add(idx - 1)
        
        # Save progress every 10 entries
        if processed % 10 == 0:
            save_progress(progress_file, processed_indices)
        
        print(f"  ✅ [{processed}/{total_entries}] Done! → Theme {theme_num} ({THEMES[theme_num]})")
        
        # Rate limiting - be nice to the API
        time.sleep(0.5)  # Small delay between requests
    
    # Final progress save
    save_progress(progress_file, processed_indices)
    
    # Close all files
    for f in theme_files.values():
        f.close()
    
    print(f"\n{'='*60}")
    print(f"Processing complete!")
    print(f"  ✅ Successfully processed: {processed}")
    print(f"  ❌ Failed: {failed}")
    print(f"  📁 Output directory: {output_dir}")
    print(f"\nCards per theme:")
    for theme_num in sorted(theme_counts.keys()):
        print(f"  Theme {theme_num:02d} ({THEMES[theme_num]}): {theme_counts[theme_num]} cards")
    print(f"{'='*60}")


if __name__ == "__main__":
    import sys
    
    input_file = "../goethe-zertifikat-b1-wortliste.csv"
    output_dir = "anki_output"
    
    # Check for test mode
    test_mode = "--test" in sys.argv
    test_theme = "--theme15" in sys.argv  # Test with theme 15 words only
    
    if test_theme:
        # For theme 15 test, we'll process first few words and filter by theme
        limit = 20  # Process more to find theme 15 words
        print("🧪 TEST MODE: Processing words for Theme 15 (Transport & Traffic)")
    else:
        limit = 5 if test_mode else None
    
    generate_anki_cards(input_file, output_dir, limit=limit)

