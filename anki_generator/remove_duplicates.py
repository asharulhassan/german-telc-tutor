#!/usr/bin/env python3
"""
Remove duplicate cards from TSV files, keeping the first occurrence of each.
"""

import glob
import csv
import os
from collections import defaultdict

def remove_duplicates():
    """Remove duplicate cards from all theme TSV files."""
    
    # Track seen cards by front text
    seen_cards = {}
    duplicates_removed = defaultdict(int)
    total_removed = 0
    
    # Process each theme file
    for f in sorted(glob.glob('anki_output/theme_*.tsv')):
        filename = os.path.basename(f)
        print(f"Processing {filename}...")
        
        # Read all cards
        cards = []
        with open(f, 'r', encoding='utf-8') as file:
            reader = csv.reader(file, delimiter='\t')
            for row in reader:
                if len(row) >= 5 and row[0].strip():
                    cards.append(row)
        
        # Filter duplicates
        unique_cards = []
        for card in cards:
            front = card[0].strip()
            if front not in seen_cards:
                seen_cards[front] = True
                unique_cards.append(card)
            else:
                duplicates_removed[filename] += 1
                total_removed += 1
                print(f"  Removed duplicate: {front[:50]}...")
        
        # Write back unique cards
        with open(f, 'w', encoding='utf-8', newline='') as file:
            writer = csv.writer(file, delimiter='\t', quoting=csv.QUOTE_MINIMAL)
            for card in unique_cards:
                writer.writerow(card)
        
        print(f"  {filename}: {len(unique_cards)} cards (removed {duplicates_removed[filename]} duplicates)\n")
    
    print(f"{'='*60}")
    print(f"Total duplicates removed: {total_removed}")
    print(f"{'='*60}")
    
    # Count final totals
    total_cards = 0
    for f in sorted(glob.glob('anki_output/theme_*.tsv')):
        count = 0
        with open(f, 'r', encoding='utf-8') as file:
            reader = csv.reader(file, delimiter='\t')
            for row in reader:
                if len(row) >= 5 and row[0].strip():
                    count += 1
        total_cards += count
        print(f"{os.path.basename(f)}: {count} cards")
    
    print(f"\n{'='*60}")
    print(f"FINAL TOTAL: {total_cards} unique cards")
    print(f"{'='*60}")


if __name__ == "__main__":
    remove_duplicates()



