#!/usr/bin/env python3
"""Test with words that have alternative meanings with prepositions"""

import sys
sys.path.insert(0, '.')

from generate_anki_cards import (
    parse_csv_file, create_prompt, call_openai_api, 
    parse_api_response, THEMES
)
import csv
import re

# Get entries
entries = parse_csv_file("../goethe-zertifikat-b1-wortliste.csv")

# Find words with alternative meanings - abhängen, ankommen, sprechen
test_words = ['abhängen', 'ankommen', 'sprechen']
test_indices = []

for idx, (word, sentences) in enumerate(entries):
    word_lower = word.lower()
    for test_word in test_words:
        if test_word in word_lower:
            # Check if we already have this word
            already_added = any(test_word in e[1].lower() for e in test_indices)
            if not already_added:
                test_indices.append((idx, word, sentences))
                break
    if len(test_indices) >= 2:  # Test with 2 words
        break

print(f"Testing with {len(test_indices)} words that should have alternative meanings")

# Open output file
output_file = open("anki_output/test_alternative_meanings.tsv", 'w', encoding='utf-8', newline='')

for idx, german_word, example_sentences in test_indices:
    print(f"\nProcessing [{idx}]: {german_word[:50]}...")
    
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
print("\n✅ Test complete! Check anki_output/test_alternative_meanings.tsv")

