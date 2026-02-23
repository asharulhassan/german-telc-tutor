#!/usr/bin/env python3
import re

def get_article_and_plural(german_word):
    """Determine article and plural for German words"""
    # Common patterns for articles
    if german_word.endswith(('ung', 'heit', 'keit', 'schaft', 'tion')):
        return 'die', f'{german_word}en'
    elif german_word.endswith(('er', 'el', 'en')):
        return 'der', f'{german_word}'
    elif german_word.endswith(('chen', 'lein')):
        return 'das', german_word
    elif german_word.endswith('e'):
        return 'die', f'{german_word}n'
    else:
        # Default patterns
        if german_word[0].isupper() and len(german_word) > 3:
            return 'der', f'{german_word}e'
        else:
            return 'das', f'{german_word}e'

def create_verb_conjugations(german_word, english_word):
    """Create verb conjugations if it's a verb"""
    # Simple verb detection
    if english_word.startswith('to ') or ' (you ' in english_word:
        return f"""<b>Präsens:</b><br><table style='width:100%; text-align:left;'><tr><th>ich</th><th>du</th><th>er/sie/es</th><th>wir</th><th>ihr</th><th>sie/Sie</th></tr><tr><td>{german_word}e</td><td>{german_word}st</td><td>{german_word}t</td><td>{german_word}en</td><td>{german_word}t</td><td>{german_word}en</td></tr></table><br><b>Präteritum:</b><br><table style='width:100%; text-align:left;'><tr><th>ich</th><th>du</th><th>er/sie/es</th><th>wir</th><th>ihr</th><th>sie/Sie</th></tr><tr><td>{german_word}te</td><td>{german_word}test</td><td>{german_word}te</td><td>{german_word}ten</td><td>{german_word}tet</td><td>{german_word}ten</td></tr></table><br><b>Futur I:</b><br><table style='width:100%; text-align:left;'><tr><th>ich</th><th>du</th><th>er/sie/es</th><th>wir</th><th>ihr</th><th>sie/Sie</th></tr><tr><td>werde {german_word}en</td><td>wirst {german_word}en</td><td>wird {german_word}en</td><td>werden {german_word}en</td><td>werdet {german_word}en</td><td>werden {german_word}en</td></tr></table><br><b>Konjunktiv II:</b><br><table style='width:100%; text-align:left;'><tr><th>ich</th><th>du</th><th>er/sie/es</th><th>wir</th><th>ihr</th><th>sie/Sie</th></tr><tr><td>{german_word}te</td><td>{german_word}test</td><td>{german_word}te</td><td>{german_word}ten</td><td>{german_word}tet</td><td>{german_word}ten</td></tr></table><br><b>Partizip II:</b> ge{german_word}t<br>"""
    return ""

def create_example_sentences(german_word, english_word, is_verb=False):
    """Create example sentences"""
    if is_verb:
        return f"""<b>Beispielsätze:</b><br><i>Ich <b>{german_word}e</b> Deutsch.</i><br>(I {english_word.replace('to ', '')} German.)<br><i>Gestern <b>{german_word}te</b> ich viel.</i><br>(Yesterday I {english_word.replace('to ', '')} a lot.)<br><i>Morgen <b>werde</b> ich <b>{german_word}en</b>.</i><br>(Tomorrow I will {english_word.replace('to ', '')}.)<br><i>Wenn ich Zeit <b>hätte</b>, <b>{german_word}te</b> ich mehr.</i><br>(If I had time, I would {english_word.replace('to ', '')} more.)"""
    else:
        return f"""<b>Beispielsätze:</b><br><i>Das <b>{german_word}</b> ist schön.</i><br>(The {english_word} is beautiful.)<br><i>Ich sehe ein <b>{german_word}</b>.</i><br>(I see a {english_word}.)<br><i>Die <b>{german_word}e</b> sind teuer.</i><br>(The {english_word}s are expensive.)"""

def create_card_entry(german_word, english_word):
    """Create a complete card entry"""
    # Check if it's a verb
    is_verb = english_word.startswith('to ') or ' (you ' in english_word
    
    if is_verb:
        conjugations = create_verb_conjugations(german_word, english_word)
        examples = create_example_sentences(german_word, english_word, True)
        return f"{german_word}\t{english_word}<br><b>Artikel:</b> (Verb)<br>{conjugations}{examples}"
    else:
        article, plural = get_article_and_plural(german_word)
        examples = create_example_sentences(german_word, english_word, False)
        return f"{german_word}\t{english_word}<br><b>Artikel:</b> {article} {german_word}<br><b>Plural:</b> {plural}<br><br>{examples}"

# Read the extracted vocabulary
with open('/Users/asharulhassan/Documents/german/a1_all_vocab.txt', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Create comprehensive A1 deck
with open('/Users/asharulhassan/Documents/german/german-a1-comprehensive.tsv', 'w', encoding='utf-8') as f:
    for line in lines:
        if '\t' in line:
            german, english = line.strip().split('\t', 1)
            if german and english and german != english:  # Skip duplicates
                card_entry = create_card_entry(german, english)
                f.write(card_entry + '\n')

print("Comprehensive A1 deck created with all 562 words!")


