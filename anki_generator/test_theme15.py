#!/usr/bin/env python3
"""Quick test for theme 15 with 3 words"""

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

# Process 3 transport-related words: abbiegen (index 1), abfahren, Abfahrt
# Let's find them first
test_indices = [1]  # abbiegen
# Find abfahren and Abfahrt
import csv as csv_module
with open("../goethe-zertifikat-b1-wortliste.csv", 'r', encoding='utf-8') as f:
    next(f)
    reader = csv_module.reader(f, quotechar='"', delimiter=',', quoting=csv_module.QUOTE_ALL, skipinitialspace=True)
    for i, row in enumerate(reader):
        word = row[0].lower()
        if 'abfahren' in word and 'abfahrt' not in word and len(test_indices) < 2:
            test_indices.append(i)
            print(f"Found abfahren at index {i}")
        elif 'abfahrt' in word and len(test_indices) < 3:
            test_indices.append(i)
            print(f"Found Abfahrt at index {i}")
            break
        if i > 20:
            break

print(f"Testing with indices: {test_indices}")

# Open output file
output_file = open("anki_output/theme_15_Transport_Traffic.tsv", 'w', encoding='utf-8', newline='')
writer = csv.writer(output_file, delimiter='\t', quoting=csv.QUOTE_MINIMAL)
# Don't write header - Anki will import it as a card if we do
# writer.writerow(["German_Front", "English_Word", "HTML_Back", "Theme_Tag", "Level_Tag"])

for idx in test_indices:
    if idx >= len(entries):
        continue
    
    german_word, example_sentences = entries[idx]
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
    
    # Clean front - remove pipe symbols
    front_clean = parsed["front"].replace('|', '')
    # Fix escaped quotes in HTML attributes
    html_back = html_back.replace('""', '"')
    
    # Get theme
    try:
        theme_num = int(parsed["theme"])
        if theme_num < 1 or theme_num > 22:
            theme_num = 15
    except:
        theme_num = 15
    
    theme_tag = f"Theme_{theme_num:02d}_{THEMES[theme_num]}"
    level_tag = "A1-B1"
    
    # Write row manually - don't quote HTML field so Anki parses it correctly
    def escape_tsv_field(field):
        field = str(field)
        return field.replace('\t', ' ').replace('\n', ' ').replace('\r', ' ')
    
    html_clean = html_back.replace('\t', ' ').replace('\n', ' ').replace('\r', ' ')
    
    front_escaped = escape_tsv_field(front_clean)
    english_escaped = escape_tsv_field(parsed["english"])
    theme_escaped = escape_tsv_field(theme_tag)
    level_escaped = escape_tsv_field(level_tag)
    
    # Don't quote HTML - write it directly
    output_file.write(f"{front_escaped}\t{english_escaped}\t{html_clean}\t{theme_escaped}\t{level_escaped}\n")
    
    print(f"  ✅ Done (Theme {theme_num})")

output_file.close()
print("\n✅ Test complete! Check anki_output/theme_15_Transport_Traffic.tsv")

