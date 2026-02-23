#!/usr/bin/env python3
"""
Regenerate missing cards identified by the missing_indices.json file.
"""

import csv
import json
import os
import sys
from generate_anki_cards import (
    create_prompt, call_openai_api, parse_api_response,
    THEMES, save_progress, load_progress
)
import re
import time

def regenerate_missing_cards(input_file: str, output_dir: str, missing_indices_file: str):
    """Regenerate cards for missing indices."""
    
    # Load missing indices
    with open(missing_indices_file, 'r') as f:
        missing_indices = set(json.load(f))
    
    print(f"🔄 Regenerating {len(missing_indices)} missing cards...\n")
    
    # Parse CSV
    entries = []
    with open(input_file, 'r', encoding='utf-8') as f:
        next(f)  # Skip header
        reader = csv.reader(f, quotechar='"', delimiter=',', quoting=csv.QUOTE_ALL, skipinitialspace=True)
        for i, row in enumerate(reader):
            if i in missing_indices:
                if len(row) >= 2:
                    word = row[0].strip()
                    sentences = row[1].strip()
                    entries.append((i, word, sentences))
    
    print(f"Found {len(entries)} entries to regenerate\n")
    
    # Open theme files in append mode
    theme_files = {}
    theme_writers = {}
    theme_counts = {}
    
    for theme_num in range(1, 23):
        theme_name = THEMES[theme_num].replace(" & ", "_").replace(" ", "_")
        filename = os.path.join(output_dir, f"theme_{theme_num:02d}_{theme_name}.tsv")
        theme_files[theme_num] = open(filename, 'a', encoding='utf-8', newline='')
        theme_writers[theme_num] = None  # We'll write manually
        theme_counts[theme_num] = 0
    
    # Process each missing entry
    processed = 0
    failed = 0
    
    for idx, (original_idx, german_word, example_sentences) in enumerate(entries, 1):
        print(f"\n[{idx}/{len(entries)}] 🔄 Processing (original index {original_idx}): {german_word[:50]}...")
        
        # Create prompt
        prompt = create_prompt(german_word, example_sentences)
        
        # Call API
        response = call_openai_api(prompt)
        
        if not response:
            print(f"  ❌ Failed to get response")
            failed += 1
            continue
        
        # Parse response
        parsed = parse_api_response(response)
        
        if not parsed["front"] or not parsed["back"]:
            print(f"  ⚠️  Incomplete response, trying to extract manually...")
            parsed["front"] = german_word.split(',')[0].strip().strip('"')
            parsed["back"] = response
            parsed["english"] = "See card back"
            parsed["theme"] = "1"
        
        # Clean and format HTML
        html_back = parsed["back"]
        
        # Post-processing (same as in generate_anki_cards.py)
        html_back = re.sub(r'<b>PREPOSITION:</b>[^<]*<br><br>\s*', '', html_back, flags=re.IGNORECASE)
        html_back = re.sub(r'<b>PREPOSITION:</b>\s*None<br><br>\s*', '', html_back, flags=re.IGNORECASE)
        
        if "[Preposition]" in parsed["front"]:
            html_back = re.sub(r'<b>Conjugation:</b>.*?<b>Perfekt:</b>[^<]*<br><br>\s*', '', html_back, flags=re.DOTALL | re.IGNORECASE)
            html_back = re.sub(r'<b>VERB TABLES:</b>.*?<b>Perfekt:</b>[^<]*<br><br>\s*', '', html_back, flags=re.DOTALL | re.IGNORECASE)
            html_back = re.sub(r'<b>ALTERNATIVE MEANINGS WITH PREPOSITIONS:</b>.*?(?=<b>EXAM-FOCUSED SENTENCE:|$)', '', html_back, flags=re.DOTALL | re.IGNORECASE)
            common_prepositions = r'(für|durch|um|mit|über|bei|von|zu|nach|auf|aus|in|an|vor|hinter|unter|neben|zwischen|gegen|ohne|seit|trotz|während|wegen)'
            html_back = re.sub(r'<b>[a-z]+\s*\+\s*' + common_prepositions + r'\s*\([^)]+\):</b>.*?<br><br>', '', html_back, flags=re.IGNORECASE | re.DOTALL)
        
        # Remove duplicate ALTERNATIVE MEANINGS sections
        alt_meanings_count = html_back.count("<b>ALTERNATIVE MEANINGS WITH PREPOSITIONS:</b>")
        if alt_meanings_count > 1:
            first_pos = html_back.find("<b>ALTERNATIVE MEANINGS WITH PREPOSITIONS:</b>")
            next_section_match = re.search(
                r'<b>(?:EXAM-FOCUSED SENTENCE|Conjugation|VERB TABLES|Adjective Information|Perfekt):</b>',
                html_back[first_pos + 50:],
                re.IGNORECASE
            )
            if next_section_match:
                first_section_end = first_pos + 50 + next_section_match.start()
            else:
                temp_match = re.search(r'<br><br>\s*(?:<b>(?:EXAM-FOCUSED|Conjugation|VERB TABLES|Adjective|Perfekt):)', html_back[first_pos:], re.IGNORECASE)
                if temp_match:
                    first_section_end = first_pos + temp_match.start() + 8
                else:
                    first_section_end = len(html_back)
            
            first_section = html_back[first_pos:first_section_end]
            html_back = re.sub(
                r'<b>ALTERNATIVE MEANINGS WITH PREPOSITIONS:</b>.*?(?=<b>(?:EXAM-FOCUSED SENTENCE|Conjugation|VERB TABLES|Adjective Information|Perfekt):|$)',
                '',
                html_back,
                flags=re.DOTALL | re.IGNORECASE
            )
            
            if "[Verb]" in parsed["front"]:
                case_req_match = re.search(r'<b>CASE REQUIREMENT:</b>[^<]*<br><br>', html_back)
                if case_req_match:
                    insert_pos = case_req_match.end()
                    html_back = html_back[:insert_pos] + ' ' + first_section + ' ' + html_back[insert_pos:]
        
        # Fix order for verbs
        if "[Verb]" in parsed["front"] and "<b>EXAM-FOCUSED SENTENCE:</b>" in html_back and "<b>Conjugation:</b>" in html_back:
            exam_pos = html_back.find("<b>EXAM-FOCUSED SENTENCE:</b>")
            conj_pos = html_back.find("<b>Conjugation:</b>")
            if exam_pos < conj_pos:
                exam_section = re.search(r'<b>EXAM-FOCUSED SENTENCE:</b>.*?(?=<b>Conjugation:|$)', html_back, re.DOTALL)
                if exam_section:
                    exam_text = exam_section.group(0)
                    html_back = html_back.replace(exam_text, '', 1)
                    perfekt_match = re.search(r'<b>Perfekt:</b>[^<]*<br><br>', html_back)
                    if perfekt_match:
                        insert_pos = perfekt_match.end()
                        html_back = html_back[:insert_pos] + ' ' + exam_text + html_back[insert_pos:]
        
        # Clean HTML
        html_back = html_back.replace('\n', ' ').replace('\r', ' ')
        html_back = re.sub(r'\s+', ' ', html_back)
        html_back = html_back.strip()
        
        # Clean front
        front_clean = parsed["front"]
        front_clean = re.sub(r'<[^>]+>', '', front_clean)
        front_clean = re.sub(r'^(der|die|das)\s+', '', front_clean, flags=re.IGNORECASE)
        
        # Check if separable verb and add pipe if missing
        separable_prefixes = ['ab', 'an', 'auf', 'aus', 'ein', 'mit', 'nach', 'vor', 'zu', 'zurück', 'weg', 'hin', 'her']
        original_word_lower = german_word.lower().split(',')[0].strip().strip('"')
        has_separable_prefix = any(original_word_lower.startswith(prefix) and len(original_word_lower) > len(prefix) for prefix in separable_prefixes)
        
        front_clean = re.sub(r'\|+', '|', front_clean)
        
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
        
        # Escape TSV fields
        def escape_tsv_field(field, force_quote=False):
            field = str(field)
            field = field.replace('\t', ' ').replace('\n', ' ').replace('\r', ' ')
            if force_quote or '"' in field or '\t' in field:
                field = '"' + field.replace('"', '""') + '"'
            return field
        
        html_clean = html_back.replace('\t', ' ').replace('\n', ' ').replace('\r', ' ')
        
        front_escaped = escape_tsv_field(front_clean)
        english_escaped = escape_tsv_field(parsed["english"])
        theme_escaped = escape_tsv_field(theme_tag)
        level_escaped = escape_tsv_field(level_tag)
        
        if '\t' in html_clean:
            html_escaped = '"' + html_clean.replace('"', '""') + '"'
        else:
            html_escaped = html_clean
        
        # Write to file
        theme_files[theme_num].write(f"{front_escaped}\t{english_escaped}\t{html_escaped}\t{theme_escaped}\t{level_escaped}\n")
        
        theme_counts[theme_num] += 1
        processed += 1
        
        print(f"  ✅ [{processed}/{len(entries)}] Done! → Theme {theme_num} ({THEMES[theme_num]})")
        
        # Rate limiting
        time.sleep(0.5)
    
    # Close all files
    for f in theme_files.values():
        f.close()
    
    print(f"\n{'='*60}")
    print(f"Regeneration complete!")
    print(f"  ✅ Successfully regenerated: {processed}")
    print(f"  ❌ Failed: {failed}")
    print(f"\nCards added per theme:")
    for theme_num in sorted(theme_counts.keys()):
        if theme_counts[theme_num] > 0:
            print(f"  Theme {theme_num:02d} ({THEMES[theme_num]}): {theme_counts[theme_num]} cards")
    print(f"{'='*60}")


if __name__ == "__main__":
    input_file = "../goethe-zertifikat-b1-wortliste.csv"
    output_dir = "anki_output"
    missing_indices_file = "anki_output/missing_indices.json"
    
    regenerate_missing_cards(input_file, output_dir, missing_indices_file)



