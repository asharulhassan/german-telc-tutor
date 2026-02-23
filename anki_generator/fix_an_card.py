#!/usr/bin/env python3
"""Fix the specific 'an' card that has infinite loop."""

import re

filepath = "anki_output/theme_01_Basics_Identification.tsv"

with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

fixed_lines = []
for line in lines:
    parts = line.split('\t')
    if len(parts) >= 3 and parts[0].strip() == "an":
        # This is the 'an' card - completely rebuild it
        # For prepositions, we want: ENGLISH TRANSLATION + valid cases (Akk, Dat, Gen) + EXAM-FOCUSED SENTENCE
        html_back = parts[2]
        
        # Extract ENGLISH TRANSLATION
        eng_match = re.search(r'<b>ENGLISH TRANSLATION:</b>([^<]*)', html_back, re.IGNORECASE)
        eng_text = eng_match.group(1).strip() if eng_match else "at, on, in"
        
        # Extract EXAM-FOCUSED SENTENCE
        exam_match = re.search(r'<b>EXAM-FOCUSED SENTENCE:</b>(.*?)(?:\t|$)', html_back, re.IGNORECASE | re.DOTALL)
        exam_text = exam_match.group(1).strip() if exam_match else ""
        
        # Rebuild with only valid cases: Akk, Dat, Gen
        new_html = f'<b>ENGLISH TRANSLATION:</b> {eng_text}<br><br>'
        new_html += '<b>an + Akk:</b> to, at (a place)<br>'
        new_html += 'Ich stelle das Buch an den Tisch.<br>'
        new_html += '<i>I put the book on the table.</i><br><br>'
        new_html += '<b>an + Dat:</b> at, on (a surface)<br>'
        new_html += 'Das Bild hängt an der Wand.<br>'
        new_html += '<i>The picture hangs on the wall.</i><br><br>'
        if exam_text:
            new_html += f'<b>EXAM-FOCUSED SENTENCE:</b><br>{exam_text}'
        
        parts[2] = new_html
        line = '\t'.join(parts)
        if not line.endswith('\n'):
            line += '\n'
    
    fixed_lines.append(line)

with open(filepath, 'w', encoding='utf-8') as f:
    f.writelines(fixed_lines)

print("✅ Fixed 'an' card!")



