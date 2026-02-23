#!/usr/bin/env python3
import re

# Case mappings for verbs and prepositions
verb_cases = {
    'antworten': '(Dat)',
    'fragen': '(Akk)',
    'gehen': '(Dat)',  # "Wie geht es dir?" - dative
    'hören': '(Akk)',
    'kommen': '(Dat)',  # "aus" takes dative
    'lesen': '(Akk)',
    'schreiben': '(Dat)',  # "an jemanden schreiben" - dative
    'sprechen': '(Akk)',
    'wissen': '(Akk)',
    'arbeiten': '(Dat)',  # "an etwas arbeiten" - dative
    'buchstabieren': '(Akk)',
    'benutzen': '(Akk)',
    'erklären': '(Dat)',  # "jemandem erklären" - dative
    'erzählen': '(Dat)',  # "jemandem erzählen" - dative
    'lernen': '(Akk)',
    'machen': '(Akk)',
    'sagen': '(Dat)',  # "jemandem sagen" - dative
    'sehen': '(Akk)',
    'spielen': '(Akk)',
    'verstehen': '(Akk)',
    'zeigen': '(Dat)',  # "jemandem zeigen" - dative
    'brauchen': '(Akk)',
    'essen': '(Akk)',
    'früh|stücken': '(Akk)',
    'kaufen': '(Akk)',
    'kosten': '(Akk)',
    'mögen': '(Akk)',
    'müssen': '(Akk)',
    'nehmen': '(Akk)',
    'ordnen': '(Akk)',
    'planen': '(Akk)',
    'schmecken': '(Dat)',  # "Das schmeckt mir" - dative
    'stehen': '(Dat)',  # "auf etwas stehen" - dative
    'streichen': '(Akk)',
    'trinken': '(Akk)',
    'unter|streichen': '(Akk)',
    'ver|binden': '(Akk)',
    'an|rufen': '(Akk)',
    'auf|stehen': '',
    'beginnen': '(Akk)',
    'fern|sehen': '(Akk)',
    'grillen': '(Akk)',
    'kochen': '(Akk)',
    'können': '(Akk)',
    'putzen': '(Akk)',
    'schlafen': '',
    'spazieren': '',
    'telefonieren': '(Dat)',  # "mit jemandem telefonieren" - dative
    'tun': '(Akk)',
    'zeichnen': '(Akk)',
    'baden': '',
    'bekommen': '(Akk)',
    'ein|kaufen': '(Akk)',
    'er|setzen': '(Akk)',
    'finden': '(Akk)',
    'hängen': '(Akk)',
    'helfen': '(Dat)',  # "jemandem helfen" - dative
    'lassen': '(Akk)',
    'sitzen': '',
    'suchen': '(Akk)',
    'waschen': '(Akk)',
    'werden': '',
    'wünschen': '(Dat)',  # "jemandem etwas wünschen" - dative
    'zahlen': '(Akk)',
    'wohnen': '(Dat)',  # "in etwas wohnen" - dative
    'leben': '(Dat)',  # "in etwas leben" - dative
    'möchten': '(Akk)',
    'haben': '(Akk)',
    'sein': '',
    'heißen': '',
    'vergleichen': '(Akk)',
}

preposition_cases = {
    'auf': '(Akk/Dat)',
    'aus': '(Dat)',
    'im': '(Dat)',  # contraction of "in dem"
    'in': '(Akk/Dat)',
    'mit': '(Dat)',
    'nach': '(Dat)',
    'über': '(Akk/Dat)',
    'an': '(Akk/Dat)',
    'für': '(Akk)',
    'durch': '(Akk)',
    'von': '(Dat)',
    'bis': '(Akk)',
    'um': '(Akk)',
    'vor': '(Dat)',
    'ab': '(Dat)',
    'bei': '(Dat)',
    'woher': '(Dat)',
    'circa': '(Akk)',
    'hinten': '',
    'neben': '(Akk/Dat)',
    'ohne': '(Akk)',
}

def add_case_to_entry(line):
    """Add case information to a verb or preposition entry."""
    if not line.strip():
        return line
    
    # Check if it's a verb or preposition entry
    if line.startswith('[Verb]'):
        # Extract the German verb from the back field
        match = re.search(r'^\[Verb\][^\t]+\t"([^"\n]+)', line)
        if match:
            verb = match.group(1).strip()
            # Remove any existing case notation
            verb_clean = re.sub(r'\s*\([^)]+\)$', '', verb)
            
            # Check if we have case info for this verb
            if verb_clean in verb_cases and verb_cases[verb_clean]:
                # Check if case is already there
                if f'({verb_cases[verb_clean][1:-1]})' not in verb:
                    # Add case after the verb
                    new_verb = f'{verb_clean} {verb_cases[verb_clean]}'
                    line = line.replace(f'"{verb}', f'"{new_verb}')
    
    elif line.startswith('[Preposition]'):
        # Extract the German preposition from the back field
        match = re.search(r'^\[Preposition\][^\t]+\t"([^"\n]+)', line)
        if match:
            prep = match.group(1).strip()
            # Remove any existing case notation
            prep_clean = re.sub(r'\s*\([^)]+\)$', '', prep)
            
            # Check if we have case info for this preposition
            if prep_clean in preposition_cases and preposition_cases[prep_clean]:
                # Check if case is already there
                if f'({preposition_cases[prep_clean][1:-1]})' not in prep:
                    # Add case after the preposition
                    new_prep = f'{prep_clean} {preposition_cases[prep_clean]}'
                    line = line.replace(f'"{prep}', f'"{new_prep}')
    
    return line

def process_file(filename):
    """Process a TSV file and add case information."""
    with open(filename, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    updated_lines = []
    for line in lines:
        updated_line = add_case_to_entry(line)
        updated_lines.append(updated_line)
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.writelines(updated_lines)
    
    print(f"Processed {filename}")

if __name__ == '__main__':
    files = [
        'anki_a1_1.tsv',
        'anki_a1_2.tsv',
        'anki_a2_1.tsv',
        'anki_a2_2.tsv',
        'anki_b1_1.tsv',
        'anki_b1_2.tsv',
    ]
    
    for file in files:
        try:
            process_file(file)
        except Exception as e:
            print(f"Error processing {file}: {e}")

