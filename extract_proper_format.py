#!/usr/bin/env python3
import PyPDF2
import re

def extract_vocabulary_proper_format(pdf_path):
    """Extract vocabulary matching the exact PDF format"""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            all_vocab = []
            
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text = page.extract_text()
                
                # Split into lines and process
                lines = text.split('\n')
                
                current_entry = {}
                
                for line in lines:
                    line = line.strip()
                    
                    # Skip headers and empty lines
                    if not line or line.startswith('Einfach gut') or line.startswith('© telc') or line.startswith('Wortschatz zu Lektion'):
                        continue
                    
                    # Look for article patterns
                    if line.startswith('der ') or line.startswith('die ') or line.startswith('das '):
                        if current_entry:
                            all_vocab.append(current_entry)
                        current_entry = {'article': line.split()[0], 'german': line.split()[1]}
                    
                    # Look for German words without articles (verbs, etc.)
                    elif line and not line.startswith('Artikel') and not line.startswith('Plural') and not line.startswith('Englisch'):
                        # Check if it's a German word (contains umlauts or common German patterns)
                        if any(char in line for char in 'äöüß') or len(line) > 2:
                            if current_entry:
                                all_vocab.append(current_entry)
                            current_entry = {'german': line}
                    
                    # Look for English translations
                    elif line and not line.startswith('der ') and not line.startswith('die ') and not line.startswith('das '):
                        if current_entry and 'english' not in current_entry:
                            current_entry['english'] = line
                
                # Add the last entry
                if current_entry:
                    all_vocab.append(current_entry)
            
            return all_vocab
            
    except Exception as e:
        print(f"Error reading {pdf_path}: {e}")
        return []

# Extract from both A1 PDFs
print("Extracting A1.1 with proper format...")
a1_1_vocab = extract_vocabulary_proper_format('/Users/asharulhassan/Documents/german/Einfach_gut_A1.1_Wortschatzliste_Englisch.pdf')

print("Extracting A1.2 with proper format...")
a1_2_vocab = extract_vocabulary_proper_format('/Users/asharulhassan/Documents/german/Einfach_gut_A1.2_Wortschatzliste_Englisch.pdf')

print(f"A1.1 vocabulary found: {len(a1_1_vocab)}")
print(f"A1.2 vocabulary found: {len(a1_2_vocab)}")

# Combine and clean
all_vocab = a1_1_vocab + a1_2_vocab
print(f"Total A1 vocabulary: {len(all_vocab)}")

# Save to file with proper format
with open('/Users/asharulhassan/Documents/german/a1_proper_format.txt', 'w', encoding='utf-8') as f:
    for entry in all_vocab:
        if 'german' in entry and 'english' in entry:
            article = entry.get('article', '')
            german = entry['german']
            english = entry['english']
            f.write(f"{article}\t{german}\t{english}\n")

print("Vocabulary saved to a1_proper_format.txt")

# Show first 20 entries
print("\nFirst 20 entries:")
for i, entry in enumerate(all_vocab[:20]):
    if 'german' in entry and 'english' in entry:
        article = entry.get('article', '')
        german = entry['german']
        english = entry['english']
        print(f"{i+1}. {article} {german} - {english}")


