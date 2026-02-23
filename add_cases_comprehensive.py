#!/usr/bin/env python3
import re

# Comprehensive case mappings for verbs
# Format: verb_base_form: case_info
verb_cases = {
    # A1 verbs
    'antworten': '(Dat)',
    'fragen': '(Akk)',
    'gehen': '(Dat)',  # "Wie geht es dir?"
    'hören': '(Akk)',
    'kommen': '(Dat)',  # "aus" takes dative
    'lesen': '(Akk)',
    'schreiben': '(Dat)',  # "an jemanden schreiben"
    'sprechen': '(Akk)',
    'wissen': '(Akk)',
    'arbeiten': '(Dat)',  # "an etwas arbeiten"
    'buchstabieren': '(Akk)',
    'benutzen': '(Akk)',
    'erklären': '(Dat)',  # "jemandem erklären"
    'erzählen': '(Dat)',  # "jemandem erzählen"
    'lernen': '(Akk)',
    'machen': '(Akk)',
    'sagen': '(Dat)',  # "jemandem sagen"
    'sehen': '(Akk)',
    'spielen': '(Akk)',
    'verstehen': '(Akk)',
    'zeigen': '(Dat)',  # "jemandem zeigen"
    'brauchen': '(Akk)',
    'essen': '(Akk)',
    'frühstücken': '(Akk)',
    'kaufen': '(Akk)',
    'kosten': '(Akk)',
    'mögen': '(Akk)',
    'müssen': '(Akk)',
    'nehmen': '(Akk)',
    'ordnen': '(Akk)',
    'planen': '(Akk)',
    'schmecken': '(Dat)',  # "Das schmeckt mir"
    'stehen': '(Dat)',  # "auf etwas stehen"
    'streichen': '(Akk)',
    'trinken': '(Akk)',
    'unterstreichen': '(Akk)',
    'verbinden': '(Akk)',
    'anrufen': '(Akk)',
    'beginnen': '(Akk)',
    'fernsehen': '(Akk)',
    'grillen': '(Akk)',
    'kochen': '(Akk)',
    'können': '(Akk)',
    'putzen': '(Akk)',
    'telefonieren': '(Dat)',  # "mit jemandem telefonieren"
    'tun': '(Akk)',
    'zeichnen': '(Akk)',
    'bekommen': '(Akk)',
    'einkaufen': '(Akk)',
    'ersetzen': '(Akk)',
    'finden': '(Akk)',
    'hängen': '(Akk)',
    'helfen': '(Dat)',  # "jemandem helfen"
    'lassen': '(Akk)',
    'suchen': '(Akk)',
    'waschen': '(Akk)',
    'wünschen': '(Dat)',  # "jemandem etwas wünschen"
    'zahlen': '(Akk)',
    'wohnen': '(Dat)',  # "in etwas wohnen"
    'leben': '(Dat)',  # "in etwas leben"
    'möchten': '(Akk)',
    'haben': '(Akk)',
    'vergleichen': '(Akk)',
    'bezahlen': '(Akk)',
    'fahren': '(Akk)',
    'geben': '(Dat/Akk)',  # "jemandem etwas geben"
    'halten': '(Akk)',
    'nachfragen': '(Dat)',  # "bei jemandem nachfragen"
    'verzögern': '(Akk)',
    'warten': '',  # "auf etwas warten" - preposition takes case, not verb
    'wollen': '(Akk)',
    'anfangen': '(Akk)',
    'ausfüllen': '(Akk)',
    'backen': '(Akk)',
    'berichten': '',  # "über etwas berichten" - preposition takes case
    'fangen': '(Akk)',
    'fotografieren': '(Akk)',
    'installieren': '(Akk)',
    
    # A2 verbs
    'abholen': '(Akk)',
    'anklicken': '(Akk)',
    'aussuchen': '(Akk)',
    'bestellen': '(Akk)',
    'chatten': '(Dat)',  # "mit jemandem chatten"
    'diskutieren': '(Akk)',
    'drucken': '(Akk)',
    'empfehlen': '(Dat)',  # "jemandem empfehlen"
    'flirten': '(Dat)',  # "mit jemandem flirten"
    'funktionieren': '',
    'googeln': '(Akk)',
    'herausfinden': '(Akk)',
    'herunterladen': '(Akk)',
    'hochladen': '(Akk)',
    'informieren': '(Akk)',
    'klicken': '(Akk)',
    'löschen': '(Akk)',
    'mailen': '(Dat)',  # "an jemanden mailen"
    'mitkommen': '',
    'mitmachen': '(Akk)',
    'nachschauen': '(Akk)',
    'reservieren': '(Akk)',
    'sinken': '',
    'speichern': '(Akk)',
    'starten': '(Akk)',
    'steigen': '',
    'tauschen': '(Akk)',
    'unternehmen': '(Akk)',
    'zuhören': '(Dat)',  # "jemandem zuhören"
    
    # B1 verbs
    'betreten': '(Akk)',
    'einchecken': '',
    'erleben': '(Akk)',
    'führen': '(Akk)',
    'füttern': '(Akk)',
    'dürfen': '(Akk)',
    'klettern': '',
    'landen': '',
    'reiten': '',
    'stören': '(Akk)',
    'streiken': '',
    'übernachten': '',
    'reisen': '',
    'verschieben': '(Akk)',
    'vereinbaren': '(Akk)',
    'akzeptieren': '(Akk)',
    'sichern': '(Akk)',
    'behalten': '(Akk)',
    'beleidigen': '(Akk)',
    'beschimpfen': '(Akk)',
    'beschweren': '(Dat)',  # "sich bei jemandem beschweren"
    'bohren': '(Akk)',
    'einhalten': '(Akk)',
    'einsetzen': '(Akk)',
    'aufstellen': '(Akk)',
    'beenden': '(Akk)',
    'entsprechen': '(Dat)',  # "etwas entsprechen"
    'erhöhen': '(Akk)',
    'anhaben': '(Akk)',
    'braten': '(Akk)',
    'frittieren': '(Akk)',
    'laufen': '',  # intransitive
    'schauen': '(Akk)',
    'stehlen': '(Akk)',
    'wandern': '',  # intransitive
    'zubereiten': '(Akk)',
    'absetzen': '(Akk)',
    'angeben': '(Akk)',
    'ausmachen': '(Akk)',
    'bereitstellen': '(Akk)',
    'besprechen': '(Akk)',
    'betätigen': '(Akk)',
    'betreffen': '(Akk)',
    'bewahren': '(Akk)',
    'bewegen': '(Akk)',
    'brennen': '',  # intransitive
    'danken': '(Dat)',  # "jemandem danken"
    'erlauben': '(Dat)',  # "jemandem erlauben"
    'erwarten': '(Akk)',
    'erwischen': '(Akk)',
    'folgen': '(Dat)',  # "jemandem folgen"
    'gefährden': '(Akk)',
    'gestalten': '(Akk)',
    'heraussuchen': '(Akk)',
    'hinfahren': '(Akk)',
    'kennzeichnen': '(Akk)',
    'kopieren': '(Akk)',
    'einreichen': '(Akk)',
    'anerkennen': '(Akk)',
    'ausstellen': '(Akk)',
    'bescheinigen': '(Dat)',  # "jemandem bescheinigen"
    'benötigen': '(Akk)',
    'bezeugen': '(Akk)',
    'vorlegen': '(Akk)',
    'enttäuschen': '(Akk)',
    'garantieren': '(Akk)',
    'gewährleisten': '(Akk)',
    'herkommen': '',  # intransitive
    'übersetzen': '(Akk)',
    'vermissen': '(Akk)',
    'beurteilen': '(Akk)',
    'fortsetzen': '(Akk)',
    'zusammenstellen': '(Akk)',
    'abschließen': '(Akk)',
    'berechnen': '(Akk)',
    'beherrschen': '(Akk)',
    'beilegen': '(Dat)',  # "etwas bei etwas beilegen"
    'bewerten': '(Akk)',
    'eingeben': '(Akk)',
    'eintragen': '(Akk)',
    'erhalten': '(Akk)',
    'entnehmen': '(Dat)',  # "etwas aus etwas entnehmen"
    'färben': '(Akk)',
    'festlegen': '(Akk)',
    'fordern': '(Akk)',
    'korrigieren': '(Akk)',
    'organisieren': '(Akk)',
    'prüfen': '(Akk)',
    'rechnen': '(Akk)',
    'reparieren': '(Akk)',
    'servieren': '(Akk)',
    'studieren': '(Akk)',
    'treffen': '(Akk)',
    'unterrichten': '(Akk)',
    'wählen': '(Akk)',
    'rauchen': '(Akk)',
    'schicken': '(Dat)',  # "jemandem schicken"
    'wechseln': '(Akk)',
    'wehtun': '(Dat)',  # "mir tut etwas weh"
    'beantworten': '(Akk)',
    'bilden': '(Akk)',
    'gucken': '(Akk)',
    'heiraten': '(Akk)',
    'packen': '(Akk)',
    'verdienen': '(Akk)',
    'anziehen': '(Akk)',
    'bringen': '(Dat/Akk)',  # "jemandem etwas bringen"
    'gefallen': '(Dat)',  # "es gefällt mir"
    'glauben': '(Dat)',  # "jemandem glauben"
    'entlasten': '(Akk)',
    'erwähnen': '(Akk)',
    'eskalieren': '(Akk)',
    'kleben': '(Akk)',
    'hämmern': '(Akk)',
    'heizen': '(Akk)',
    'lüften': '(Akk)',
    'nachprüfen': '(Akk)',
    'protestieren': '',  # "gegen etwas protestieren" - preposition takes case
    'sammeln': '(Akk)',
    'sortieren': '(Akk)',
    'zwingen': '(Akk)',
    'verletzen': '(Akk)',
    'wegräumen': '(Akk)',
    'zugeben': '(Akk)',
    'zurücklassen': '(Akk)',
    'zustimmen': '(Dat)',  # "jemandem zustimmen"
    'ankündigen': '(Akk)',
    'verschmutzen': '(Akk)',
    'beobachten': '(Akk)',
    'recyceln': '(Akk)',
    'schaden': '(Dat)',  # "jemandem schaden"
    'schützen': '(Akk)',
    'umdrehen': '(Akk)',
    'umgehen': '(Akk)',
    'verändern': '(Akk)',
    'verseuchen': '(Akk)',
    'mitbringen': '(Akk)',
    'nachdenken': '',  # "über etwas nachdenken" - preposition takes case
    'kümmern': '',  # "sich um etwas kümmern" - preposition takes case
    'meistern': '(Akk)',
    'kontrollieren': '(Akk)',
    'schneiden': '(Akk)',
    'senden': '(Akk)',
    'spezialisieren': '',  # "sich auf etwas spezialisieren" - preposition takes case
    'aushelfen': '(Dat)',  # "jemandem aushelfen"
    'zaubern': '(Akk)',
    'umschulen': '(Akk)',
    'ablegen': '(Akk)',
    'anmachen': '(Akk)',
    'anschauen': '(Akk)',
    'aufmachen': '(Akk)',
    'öffnen': '(Akk)',
    'verschlafen': '(Akk)',
    'einschalten': '(Akk)',
    'kippen': '(Akk)',
    'rasieren': '(Akk)',
    'reduzieren': '(Akk)',
    'verschwenden': '(Akk)',
    'abstellen': '(Akk)',
    'schließen': '(Akk)',
    'zusammenarbeiten': '(Dat)',  # "mit jemandem zusammenarbeiten"
    'abnehmen': '(Akk)',
}

# Comprehensive case mappings for prepositions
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
    'circa': '(Akk)',
    'neben': '(Akk/Dat)',
    'ohne': '(Akk)',
    'zwischen': '(Akk/Dat)',
    'unter': '(Akk/Dat)',
    'hinter': '(Akk/Dat)',
    'trotz': '(Gen)',
    'wegen': '(Gen)',
    'während': '(Gen)',
    'statt': '(Gen)',
    'innerhalb': '(Gen)',
    'außerhalb': '(Gen)',
}

def extract_verb_base(verb_text):
    """Extract the base form of a verb, handling separable verbs."""
    # Remove case notation if present
    verb_text = re.sub(r'\s*\([^)]+\)$', '', verb_text).strip()
    
    # Handle separable verbs (with |)
    if '|' in verb_text:
        # For separable verbs, check both the full form and base
        parts = verb_text.split('|')
        base = parts[0] + parts[1]  # e.g., "anrufen" from "an|rufen"
        return base, verb_text
    else:
        return verb_text, verb_text

def add_case_to_entry(line):
    """Add case information to a verb or preposition entry."""
    if not line.strip():
        return line
    
    # Check if it's a verb entry
    if line.startswith('[Verb]'):
        # Extract the German verb from the back field
        match = re.search(r'^\[Verb\][^\t]+\t"([^"\n]+)', line)
        if match:
            verb = match.group(1).strip()
            verb_clean, verb_original = extract_verb_base(verb)
            
            # Check if we have case info for this verb
            if verb_clean in verb_cases and verb_cases[verb_clean]:
                # Check if case is already there
                case_str = verb_cases[verb_clean][1:-1]  # Remove parentheses
                if f'({case_str})' not in verb:
                    # Add case after the verb
                    if '|' in verb_original:
                        # For separable verbs, add case after the base
                        new_verb = f'{verb_original} {verb_cases[verb_clean]}'
                    else:
                        new_verb = f'{verb_clean} {verb_cases[verb_clean]}'
                    line = line.replace(f'"{verb}', f'"{new_verb}', 1)
    
    # Check if it's a preposition entry
    elif line.startswith('[Preposition]'):
        # Extract the German preposition from the back field
        match = re.search(r'^\[Preposition\][^\t]+\t"([^"\n]+)', line)
        if match:
            prep = match.group(1).strip()
            # Remove any existing case notation
            prep_clean = re.sub(r'\s*\([^)]+\)$', '', prep).strip()
            
            # Check if we have case info for this preposition
            if prep_clean in preposition_cases and preposition_cases[prep_clean]:
                # Check if case is already there
                case_str = preposition_cases[prep_clean][1:-1]
                if f'({case_str})' not in prep:
                    # Add case after the preposition
                    new_prep = f'{prep_clean} {preposition_cases[prep_clean]}'
                    line = line.replace(f'"{prep}', f'"{new_prep}', 1)
    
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

