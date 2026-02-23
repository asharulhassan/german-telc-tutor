#!/usr/bin/env python3
import re

# Reflexive verbs mapping: verb_base: (reflexive_type, preposition, case)
# reflexive_type: 'sich' (accusative) or 'sich (Dat)' (dative)
reflexive_verbs = {
    'erkälten': ('sich', '', ''),
    'aufregen': ('sich', 'auf', 'Akk'),
    'freuen': ('sich', 'auf/über', 'Akk'),  # Can take both "auf" and "über"
    'setzen': ('sich', '', ''),
    'verlieben': ('sich', 'in', 'Akk'),
    'bedanken': ('sich', 'bei/für', 'Dat/Akk'),  # "bei jemandem" (Dat) or "für etwas" (Akk)
    'beeilen': ('sich', '', ''),
    'wohlfühlen': ('sich', '', ''),
    'interessieren': ('sich', 'für', 'Akk'),
    'kümmern': ('sich', 'um', 'Akk'),
    'erinnern': ('sich', 'an', 'Akk'),
    'vorbereiten': ('sich', 'auf', 'Akk'),
    'entscheiden': ('sich', 'für', 'Akk'),
    'beschweren': ('sich', 'bei/über', 'Dat/Akk'),
    'bemühen': ('sich', 'um', 'Akk'),
    'beschäftigen': ('sich', 'mit', 'Dat'),
    'gewöhnen': ('sich', 'an', 'Akk'),
    'verlassen': ('sich', 'auf', 'Akk'),
    'wundern': ('sich', 'über', 'Akk'),
    'entschuldigen': ('sich', 'bei/für', 'Dat/Akk'),
    'beziehen': ('sich', 'auf', 'Akk'),
    'versichern': ('sich', '', ''),
}

# Verbs with prepositions (non-reflexive)
verbs_with_prepositions = {
    'denken': ('an', 'Akk'),
    'warten': ('auf', 'Akk'),
    'arbeiten': ('an', 'Dat'),
    'nachfragen': ('bei', 'Dat'),
    'nachdenken': ('über', 'Akk'),
    'protestieren': ('gegen', 'Akk'),
    'berichten': ('über', 'Akk'),
    'sprechen': ('über', 'Akk'),  # Can also take "mit" (Dat)
    'spezialisieren': ('auf', 'Akk'),
    'ankommen': ('auf', 'Akk'),  # "es kommt auf etwas an"
    'bitten': ('um', 'Akk'),
    'sorgen': ('für', 'Akk'),
    'teilnehmen': ('an', 'Dat'),
    'abhängen': ('von', 'Dat'),
    'träumen': ('von', 'Dat'),
    'bestehen': ('auf', 'Dat'),
    'hoffen': ('auf', 'Akk'),
    'reagieren': ('auf', 'Akk'),
    'verzichten': ('auf', 'Akk'),
}

def extract_verb_base(verb_text):
    """Extract the base form of a verb, handling separable verbs and reflexive pronouns."""
    # Remove case notation if present
    verb_text = re.sub(r'\s*\([^)]+\)$', '', verb_text).strip()
    original = verb_text
    
    # Remove "sich" if present
    verb_text = re.sub(r'^sich\s+', '', verb_text, flags=re.IGNORECASE).strip()
    
    # Remove preposition info if present
    verb_text = re.sub(r'\s*\+.*$', '', verb_text).strip()
    
    # Handle separable verbs (with |)
    if '|' in verb_text:
        parts = verb_text.split('|')
        base = parts[0] + parts[1]
        return base, original
    else:
        return verb_text, original

def add_reflexive_and_preposition_info(line):
    """Add reflexive notation and preposition info to a verb entry."""
    if not line.strip() or not line.startswith('[Verb]'):
        return line
    
    # Extract the German verb from the back field
    match = re.search(r'^\[Verb\][^\t]+\t"([^"\n]+)', line)
    if not match:
        return line
    
    verb = match.group(1).strip()
    verb_clean, verb_original = extract_verb_base(verb)
    
    # Remove any existing case notation
    verb_clean_no_case = re.sub(r'\s*\([^)]+\)$', '', verb_clean).strip()
    
    # Check if it's a reflexive verb
    if verb_clean_no_case in reflexive_verbs:
        reflexive_info = reflexive_verbs[verb_clean_no_case]
        reflexive_type = reflexive_info[0]
        prep = reflexive_info[1]
        case = reflexive_info[2]
        
        new_verb = verb_original
        
        # Check if "sich" is already in the verb
        if 'sich' not in verb.lower():
            # Add "sich" before the verb
            if '|' in verb_original:
                # For separable verbs, add "sich" before the prefix
                new_verb = f'sich {verb_original}'
            else:
                new_verb = f'sich {verb_original}'
        
        # Add preposition and case info if available (even if "sich" was already there)
        if prep:
            # Check if preposition info already exists (with or without case)
            prep_pattern = r'\+ ' + prep.replace('/', '|').replace('(', r'\(').replace(')', r'\)')
            if not re.search(prep_pattern, new_verb, re.IGNORECASE):
                prep_info = f' + {prep} ({case})'
                new_verb = new_verb + prep_info
            else:
                # Preposition exists but check if case is missing
                if case and not re.search(r'\([^)]*' + case + r'[^)]*\)', new_verb):
                    # Find where the preposition info ends and add case
                    prep_match = re.search(prep_pattern + r'[^(]*', new_verb, re.IGNORECASE)
                    if prep_match and '(' not in prep_match.group():
                        # Case is missing, add it
                        new_verb = new_verb.replace(prep_match.group(), prep_match.group() + f' ({case})')
        elif case:
            # If there's a case but no preposition, add it
            if not re.search(r'\([^)]*' + case + r'[^)]*\)', new_verb):
                new_verb = new_verb + f' ({case})'
        
        if new_verb != verb_original:
            line = line.replace(f'"{verb}', f'"{new_verb}', 1)
    
    # Check if it's a verb with preposition (non-reflexive)
    elif verb_clean_no_case in verbs_with_prepositions:
        prep_info = verbs_with_prepositions[verb_clean_no_case]
        prep = prep_info[0]
        case = prep_info[1]
        
        # Add preposition info if not already present
        prep_pattern = f'\\+ {prep} \\({case}\\)'
        if not re.search(prep_pattern, verb):
            # Check if case is already there
            if f'({case})' not in verb:
                new_verb = f'{verb_original} + {prep} ({case})'
                line = line.replace(f'"{verb}', f'"{new_verb}', 1)
    
    return line

def process_file(filename):
    """Process a TSV file and add reflexive/preposition info."""
    with open(filename, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    updated_lines = []
    for line in lines:
        updated_line = add_reflexive_and_preposition_info(line)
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

