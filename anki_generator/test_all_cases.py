#!/usr/bin/env python3
"""Test all word types: trennbar, reflexive, basic verb, verb with multiple meanings, noun, adjective, preposition"""

import sys
sys.path.insert(0, '.')

from generate_anki_cards import (
    parse_csv_file, create_prompt, call_openai_api, 
    parse_api_response, THEMES
)
import re

# Get entries
entries = parse_csv_file("../goethe-zertifikat-b1-wortliste.csv")

# Test cases - find by searching for the words
test_cases = []

# Find each word type
for idx, (word, sentences) in enumerate(entries):
    word_lower = word.lower()
    
    # 1. Trennbar verb: abbiegen
    if "abbiegen" in word_lower and "abbiegen" not in [t[1] for t in test_cases]:
        test_cases.append((idx, "abbiegen", "Trennbar verb"))
    
    # 2. Reflexive verb: anmelden (sich anmelden)
    if "anmelden" in word_lower and "anmelden" not in [t[1] for t in test_cases]:
        test_cases.append((idx, "anmelden", "Reflexive verb (sich anmelden)"))
    
    # 3. Basic verb with one meaning: abfahren
    if "abfahren" in word_lower and "abfahren" not in [t[1] for t in test_cases]:
        test_cases.append((idx, "abfahren", "Basic verb with one meaning"))
    
    # 4. Verb with multiple meanings: ankommen
    if "ankommen" in word_lower and "ankommen" not in [t[1] for t in test_cases]:
        test_cases.append((idx, "ankommen", "Verb with multiple meanings"))
    
    # 5. Noun: Abfahrt
    if "abfahrt" in word_lower and "abfahrt" not in [t[1] for t in test_cases] and "abfahren" not in word_lower:
        test_cases.append((idx, "Abfahrt", "Noun"))
    
    # 6. Preposition: ab (standalone, not part of a verb)
    if word_lower.strip('"').strip() == "ab" and "ab" not in [t[1] for t in test_cases]:
        test_cases.append((idx, "ab", "Preposition"))
    
    # 7. Adjective: find one (only if we have 6 already)
    if len(test_cases) == 6:  # After finding the first 6
        if any(adj in word_lower for adj in ['gut', 'schlecht', 'groß', 'klein', 'neu', 'alt']) and ',' not in word and '[' not in word and word_lower not in [t[1].lower() for t in test_cases]:
            test_cases.append((idx, word.split(',')[0].strip().strip('"'), "Adjective"))
            break
    
    if len(test_cases) >= 7:
        break

# Find an adjective
for idx, (word, sentences) in enumerate(entries):
    word_lower = word.lower()
    # Look for common adjectives
    if any(adj in word_lower for adj in ['gut', 'schlecht', 'groß', 'klein', 'neu', 'alt']) and ',' not in word:
        test_cases.append((idx, word.split(',')[0].strip().strip('"'), "Adjective"))
        break

print(f"Testing {len(test_cases)} word types:\n")
for idx, word, desc in test_cases:
    print(f"  {desc}: {word} (index {idx})")

# Open output file
output_file = open("anki_output/test_all_cases.tsv", 'w', encoding='utf-8', newline='')

for idx, word_name, desc in test_cases:
    if idx >= len(entries):
        print(f"\n⚠️  Index {idx} out of range, skipping {word_name}")
        continue
    
    german_word, example_sentences = entries[idx]
    print(f"\n[{desc}] Processing: {german_word[:60]}...")
    
    # Create prompt
    prompt = create_prompt(german_word, example_sentences)
    
    # Call API
    response = call_openai_api(prompt)
    
    if not response:
        print(f"  ❌ Failed")
        continue
    
    # Parse response
    parsed = parse_api_response(response)
    
    if not parsed["front"] or not parsed["back"]:
        print(f"  ⚠️  Incomplete response")
        continue
    
    # Clean HTML - single line
    html_back = parsed["back"]
    html_back = html_back.replace('\n', ' ').replace('\r', ' ')
    html_back = re.sub(r'\s+', ' ', html_back)
    html_back = html_back.strip()
    
    # Clean front - simple
    front_clean = parsed["front"]
    front_clean = re.sub(r'<[^>]+>', '', front_clean)
    front_clean = re.sub(r'^(der|die|das)\s+', '', front_clean, flags=re.IGNORECASE)
    
    # Add pipe for separable verbs
    separable_prefixes = ['ab', 'an', 'auf', 'aus', 'ein', 'mit', 'nach', 'vor', 'zu', 'zurück', 'weg', 'hin', 'her']
    original_word_lower = german_word.lower().split(',')[0].strip().strip('"')
    has_separable_prefix = any(original_word_lower.startswith(prefix) and len(original_word_lower) > len(prefix) for prefix in separable_prefixes)
    
    if has_separable_prefix and '|' not in front_clean:
        word_type_match = re.search(r'(\s*\[.*?\])$', front_clean)
        word_part = front_clean[:word_type_match.start()] if word_type_match else front_clean
        suffix = word_type_match.group(1) if word_type_match else ''
        for prefix in separable_prefixes:
            if word_part.lower().startswith(prefix) and len(word_part) > len(prefix):
                word_part = word_part[:len(prefix)] + '|' + word_part[len(prefix):]
                break
        front_clean = word_part + suffix
    
    # Remove duplicate pipes
    front_clean = re.sub(r'\|+', '|', front_clean)
    
    # Get theme
    try:
        theme_num = int(parsed["theme"])
        if theme_num < 1 or theme_num > 22:
            theme_num = 1
    except:
        theme_num = 1
    
    theme_tag = f"Theme_{theme_num:02d}_{THEMES[theme_num]}"
    level_tag = "A1-B1"
    
    # Write row manually
    def escape_tsv_field(field):
        field = str(field)
        return field.replace('\t', ' ').replace('\n', ' ').replace('\r', ' ')
    
    html_clean = html_back.replace('\t', ' ').replace('\n', ' ').replace('\r', ' ')
    front_escaped = escape_tsv_field(front_clean)
    english_escaped = escape_tsv_field(parsed["english"])
    theme_escaped = escape_tsv_field(theme_tag)
    level_escaped = escape_tsv_field(level_tag)
    
    output_file.write(f"{front_escaped}\t{english_escaped}\t{html_clean}\t{theme_escaped}\t{level_escaped}\n")
    
    print(f"  ✅ Done (Theme {theme_num})")

output_file.close()
print("\n✅ Test complete! Check anki_output/test_all_cases.tsv")

