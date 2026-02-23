#!/usr/bin/env python3
"""
Fix existing Anki cards that have the infinite loop issue with prepositions.
Removes invalid "preposition + preposition" combinations and duplicate sections.
"""

import os
import re
import glob
from collections import defaultdict

def fix_preposition_card(html_back: str) -> str:
    """Fix a preposition card by removing invalid combinations."""
    original = html_back
    
    # For prepositions, completely remove ALTERNATIVE MEANINGS section
    # Prepositions should only show different cases (Akk, Dat, Gen) under ENGLISH TRANSLATION
    # First, find where ENGLISH TRANSLATION ends
    eng_trans_match = re.search(r'<b>ENGLISH TRANSLATION:</b>.*?<br><br>', html_back, re.DOTALL | re.IGNORECASE)
    if eng_trans_match:
        eng_end = eng_trans_match.end()
        # Find EXAM-FOCUSED SENTENCE
        exam_match = re.search(r'<b>EXAM-FOCUSED SENTENCE:</b>', html_back, re.IGNORECASE)
        if exam_match:
            exam_start = exam_match.start()
            # Remove everything between ENGLISH TRANSLATION and EXAM-FOCUSED SENTENCE
            # But keep valid case patterns (Akk, Dat, Gen) - extract them first
            middle_section = html_back[eng_end:exam_start]
            # Extract valid patterns: "preposition + Akk", "preposition + Dat", "preposition + Gen"
            valid_patterns = re.findall(
                r'<b>([a-z]+)\s*\+\s*(Akk|Dat|Gen):</b>.*?<br><br>',
                middle_section,
                re.IGNORECASE | re.DOTALL
            )
            
            # Rebuild: ENGLISH TRANSLATION + valid patterns + EXAM-FOCUSED SENTENCE
            new_middle = ""
            if valid_patterns:
                # Reconstruct valid patterns
                for prep, case in valid_patterns:
                    # Find the full pattern with sentence
                    pattern_match = re.search(
                        rf'<b>{re.escape(prep)}\s*\+\s*{re.escape(case)}:</b>.*?<br><br>',
                        middle_section,
                        re.IGNORECASE | re.DOTALL
                    )
                    if pattern_match:
                        new_middle += pattern_match.group(0)
            
            html_back = html_back[:eng_end] + new_middle + html_back[exam_start:]
        else:
            # No EXAM-FOCUSED SENTENCE, remove everything after ENGLISH TRANSLATION except valid patterns
            rest = html_back[eng_end:]
            valid_patterns = re.findall(
                r'<b>([a-z]+)\s*\+\s*(Akk|Dat|Gen):</b>.*?<br><br>',
                rest,
                re.IGNORECASE | re.DOTALL
            )
            new_rest = ""
            for prep, case in valid_patterns:
                pattern_match = re.search(
                    rf'<b>{re.escape(prep)}\s*\+\s*{re.escape(case)}:</b>.*?<br><br>',
                    rest,
                    re.IGNORECASE | re.DOTALL
                )
                if pattern_match:
                    new_rest += pattern_match.group(0)
            html_back = html_back[:eng_end] + new_rest
    
    # Remove any remaining ALTERNATIVE MEANINGS sections
    html_back = re.sub(
        r'<b>ALTERNATIVE MEANINGS WITH PREPOSITIONS:</b>.*?(?=<b>EXAM-FOCUSED SENTENCE:|$)',
        '',
        html_back,
        flags=re.DOTALL | re.IGNORECASE
    )
    
    # Remove invalid "preposition + preposition" combinations (like "an + für")
    common_prepositions = r'(für|durch|um|mit|über|bei|von|zu|nach|auf|aus|in|an|vor|hinter|unter|neben|zwischen|gegen|ohne|seit|trotz|während|wegen)'
    html_back = re.sub(
        r'<b>[a-z]+\s*\+\s*' + common_prepositions + r'\s*\([^)]+\):</b>.*?<br><br>',
        '',
        html_back,
        flags=re.IGNORECASE | re.DOTALL
    )
    
    return html_back


def fix_tsv_file(filepath: str) -> tuple[int, int]:
    """Fix all cards in a TSV file. Returns (fixed_count, total_count)."""
    fixed_count = 0
    total_count = 0
    
    # Read all lines
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Process each line
    fixed_lines = []
    for line in lines:
        total_count += 1
        parts = line.split('\t')
        if len(parts) >= 3:
            front = parts[0]
            html_back = parts[2]
            
            # Check if this is a preposition card with issues
            if "[Preposition]" in front or "[preposition]" in front.lower():
                original_html = html_back
                html_back = fix_preposition_card(html_back)
                if html_back != original_html:
                    fixed_count += 1
                    parts[2] = html_back
                    # Rejoin with tabs, ensuring we preserve all fields
                    line = '\t'.join(parts)
                    if not line.endswith('\n'):
                        line += '\n'
            
            # Also check for duplicate ALTERNATIVE MEANINGS sections in verbs
            elif "[Verb]" in front or "[verb]" in front.lower():
                if html_back.count("<b>ALTERNATIVE MEANINGS WITH PREPOSITIONS:</b>") > 1:
                    # Remove duplicates, keep first
                    first_pos = html_back.find("<b>ALTERNATIVE MEANINGS WITH PREPOSITIONS:</b>")
                    next_section_match = re.search(
                        r'<b>(?:EXAM-FOCUSED SENTENCE|Conjugation|VERB TABLES|Adjective Information|Perfekt):</b>',
                        html_back[first_pos + 50:],
                        re.IGNORECASE
                    )
                    if next_section_match:
                        first_section_end = first_pos + 50 + next_section_match.start()
                    else:
                        first_section_end = len(html_back)
                    
                    first_section = html_back[first_pos:first_section_end]
                    html_back = re.sub(
                        r'<b>ALTERNATIVE MEANINGS WITH PREPOSITIONS:</b>.*?(?=<b>(?:EXAM-FOCUSED SENTENCE|Conjugation|VERB TABLES|Adjective Information|Perfekt):|$)',
                        '',
                        html_back,
                        flags=re.DOTALL | re.IGNORECASE
                    )
                    
                    case_req_match = re.search(r'<b>CASE REQUIREMENT:</b>[^<]*<br><br>', html_back)
                    if case_req_match:
                        insert_pos = case_req_match.end()
                        html_back = html_back[:insert_pos] + ' ' + first_section + ' ' + html_back[insert_pos:]
                    
                    parts[2] = html_back
                    line = '\t'.join(parts)
                    fixed_count += 1
        
        fixed_lines.append(line)
    
    # Write back
    if fixed_count > 0:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.writelines(fixed_lines)
    
    return fixed_count, total_count


def main():
    """Fix all TSV files in anki_output directory."""
    output_dir = "anki_output"
    tsv_files = glob.glob(os.path.join(output_dir, "*.tsv"))
    
    total_fixed = 0
    total_cards = 0
    
    print(f"🔍 Found {len(tsv_files)} TSV files to check...\n")
    
    for filepath in sorted(tsv_files):
        filename = os.path.basename(filepath)
        fixed, total = fix_tsv_file(filepath)
        total_fixed += fixed
        total_cards += total
        if fixed > 0:
            print(f"✅ {filename}: Fixed {fixed} out of {total} cards")
        else:
            print(f"✓  {filename}: No issues found ({total} cards)")
    
    print(f"\n{'='*60}")
    print(f"Summary: Fixed {total_fixed} cards out of {total_cards} total")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()

