#!/usr/bin/env python3
"""
Script to check what sports are mentioned in the s.txt file
"""

def check_sports_in_file():
    file_path = 's.txt'
    
    sports = set()
    
    with open(file_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()
        
        # Skip the header line
        if lines and lines[0].startswith('Municipality'):
            lines = lines[1:]
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            try:
                # Split by tab
                parts = line.split('\t')
                if len(parts) == 3:
                    municipality, sport_name, country = parts
                    sports.add(sport_name.strip())
            except Exception as e:
                print(f"Error processing line: {line}")
                continue
    
    print("Unique sports in s.txt file:")
    print("=" * 40)
    for sport in sorted(sports):
        print(f"- {sport}")
    
    print(f"\nTotal unique sports: {len(sports)}")

if __name__ == "__main__":
    check_sports_in_file()