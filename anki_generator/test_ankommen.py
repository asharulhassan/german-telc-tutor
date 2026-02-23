#!/usr/bin/env python3
"""Test ankommen which should have alternative meanings"""

import sys
sys.path.insert(0, '.')

from generate_anki_cards import (
    parse_csv_file, create_prompt, call_openai_api, 
    parse_api_response, THEMES
)
import re

# Get entries
entries = parse_csv_file("../goethe-zertifikat-b1-wortliste.csv")

# Find ankommen (index 88)
idx = 88
german_word, example_sentences = entries[idx]

print(f"Testing: {german_word}")
print(f"Sentences: {example_sentences[:100]}...\n")

# Create prompt
prompt = create_prompt(german_word, example_sentences)

# Call API
response = call_openai_api(prompt)

if response:
    print("Response preview:")
    print(response[:500])
    print("\n" + "="*60)
    
    # Parse response
    parsed = parse_api_response(response)
    
    # Clean HTML
    html_back = parsed["back"]
    html_back = html_back.replace('\n', ' ').replace('\r', ' ')
    html_back = re.sub(r'\s+', ' ', html_back)
    html_back = html_back.strip()
    
    # Clean front
    front_clean = parsed["front"]
    front_clean = re.sub(r'<[^>]+>', '', front_clean)
    front_clean = re.sub(r'^(der|die|das)\s+', '', front_clean, flags=re.IGNORECASE)
    
    # Add pipe if needed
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
    
    front_clean = re.sub(r'\|+', '|', front_clean)
    
    # Write to file
    output_file = open("anki_output/test_ankommen.tsv", 'w', encoding='utf-8', newline='')
    html_clean = html_back.replace('\t', ' ').replace('\n', ' ').replace('\r', ' ')
    output_file.write(f"{front_clean}\t{parsed['english']}\t{html_clean}\tTheme_15_Transport & Traffic\tA1-B1\n")
    output_file.close()
    
    print(f"\nFront: {front_clean}")
    print(f"\nHas ALTERNATIVE MEANINGS section? {'ALTERNATIVE MEANINGS' in html_back}")
    print(f"\n✅ Saved to anki_output/test_ankommen.tsv")
else:
    print("❌ Failed to get response")

