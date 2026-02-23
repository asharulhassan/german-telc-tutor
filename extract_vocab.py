#!/usr/bin/env python3
import PyPDF2
import re

def extract_vocabulary_from_pdf(pdf_path):
    """Extract vocabulary from PDF with proper parsing"""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            all_vocab = []
            
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text = page.extract_text()
                
                # Split into lines and process
                lines = text.split('\n')
                
                for line in lines:
                    line = line.strip()
                    
                    # Skip headers and empty lines
                    if not line or line.startswith('Einfach gut') or line.startswith('© telc') or line.startswith('Artikel Deutsch'):
                        continue
                    
                    # Look for vocabulary entries
                    # Pattern: Artikel Deutsch Plural Englisch Beispielsatz
                    # Example: der Abend Abende evening Guten Abend!
                    
                    parts = line.split()
                    if len(parts) >= 4:
                        # Check if it looks like a vocabulary entry
                        if (parts[0] in ['der', 'die', 'das', 'ein', 'eine', 'einen', 'einer', 'einem', 'eines', 'einer', 'einem']) or \
                           (len(parts[0]) > 2 and not parts[0].startswith('Wortschatz') and not parts[0].startswith('Lektion')):
                            
                            # Try to parse the entry
                            if len(parts) >= 3:
                                german_word = parts[1] if parts[0] in ['der', 'die', 'das'] else parts[0]
                                english_translation = parts[-1] if len(parts) >= 3 else ""
                                
                                # Clean up the entries
                                german_word = re.sub(r'[^\w\s]', '', german_word)
                                english_translation = re.sub(r'[^\w\s]', '', english_translation)
                                
                                if len(german_word) > 1 and len(english_translation) > 1:
                                    all_vocab.append((german_word, english_translation))
            
            return all_vocab
            
    except Exception as e:
        print(f"Error reading {pdf_path}: {e}")
        return []

# Extract from both A1 PDFs
print("Extracting A1.1 vocabulary...")
a1_1_vocab = extract_vocabulary_from_pdf('/Users/asharulhassan/Documents/german/Einfach_gut_A1.1_Wortschatzliste_Englisch.pdf')

print("Extracting A1.2 vocabulary...")
a1_2_vocab = extract_vocabulary_from_pdf('/Users/asharulhassan/Documents/german/Einfach_gut_A1.2_Wortschatzliste_Englisch.pdf')

print(f"A1.1 vocabulary found: {len(a1_1_vocab)}")
print(f"A1.2 vocabulary found: {len(a1_2_vocab)}")

# Combine and remove duplicates
all_vocab = list(set(a1_1_vocab + a1_2_vocab))
print(f"Total unique A1 vocabulary: {len(all_vocab)}")

# Save to file
with open('/Users/asharulhassan/Documents/german/a1_all_vocab.txt', 'w', encoding='utf-8') as f:
    for german, english in sorted(all_vocab):
        f.write(f"{german}\t{english}\n")

print("Vocabulary saved to a1_all_vocab.txt")

# Show first 20 entries
print("\nFirst 20 entries:")
for i, (german, english) in enumerate(sorted(all_vocab)[:20]):
    print(f"{i+1}. {german} - {english}")


