#!/usr/bin/env python3
import PyPDF2
import sys
import re

def extract_pdf_content(pdf_path):
    """Extract text content from PDF file"""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text += page.extract_text() + "\n"
            
            return text
    except Exception as e:
        print(f"Error reading {pdf_path}: {e}")
        return ""

def clean_and_parse_vocabulary(text):
    """Parse vocabulary from PDF text"""
    lines = text.split('\n')
    vocabulary = []
    
    for line in lines:
        line = line.strip()
        if line and not line.startswith('%') and not line.startswith('PDF'):
            # Look for German-English pairs
            # Common patterns: "German word" - "English translation"
            if ' - ' in line or '\t' in line:
                parts = line.split(' - ') if ' - ' in line else line.split('\t')
                if len(parts) >= 2:
                    german = parts[0].strip()
                    english = parts[1].strip()
                    if german and english and len(german) > 1 and len(english) > 1:
                        vocabulary.append((german, english))
    
    return vocabulary

# Extract from A1.1
print("Extracting A1.1 content...")
a1_1_text = extract_pdf_content('/Users/asharulhassan/Documents/german/Einfach_gut_A1.1_Wortschatzliste_Englisch.pdf')
a1_1_vocab = clean_and_parse_vocabulary(a1_1_text)

# Extract from A1.2
print("Extracting A1.2 content...")
a1_2_text = extract_pdf_content('/Users/asharulhassan/Documents/german/Einfach_gut_A1.2_Wortschatzliste_Englisch.pdf')
a1_2_vocab = clean_and_parse_vocabulary(a1_2_text)

print(f"A1.1 vocabulary found: {len(a1_1_vocab)}")
print(f"A1.2 vocabulary found: {len(a1_2_vocab)}")

# Combine and save
all_vocab = a1_1_vocab + a1_2_vocab
print(f"Total A1 vocabulary: {len(all_vocab)}")

# Save to file
with open('/Users/asharulhassan/Documents/german/a1_extracted_vocab.txt', 'w', encoding='utf-8') as f:
    for german, english in all_vocab:
        f.write(f"{german}\t{english}\n")

print("Vocabulary saved to a1_extracted_vocab.txt")


