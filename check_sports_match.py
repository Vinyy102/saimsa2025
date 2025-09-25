#!/usr/bin/env python3
"""
Script to check sports matching between s.txt file and database.
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app, db
from app.models import Sport

def check_sports_match():
    app = create_app()
    
    with app.app_context():
        # Get all available sports from database
        sports = Sport.query.all()
        sport_names = {sport.name.lower(): sport for sport in sports}
        print(f"Available sports in database ({len(sports)} total):")
        for sport in sports:
            print(f"  - {sport.name}")
        
        # Read the s.txt file
        file_path = os.path.join(os.path.dirname(__file__), 's.txt')
        
        if not os.path.exists(file_path):
            print(f"Error: File {file_path} not found.")
            return
        
        # Collect all sports from the file
        file_sports = set()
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
                        file_sports.add(sport_name.strip().lower())
                except Exception as e:
                    continue
        
        print(f"\nSports in s.txt file ({len(file_sports)} unique sports):")
        sorted_file_sports = sorted(list(file_sports))
        for sport in sorted_file_sports:
            print(f"  - {sport}")
        
        # Check which sports match
        matching_sports = set()
        non_matching_sports = set()
        
        for sport in file_sports:
            if sport in sport_names:
                matching_sports.add(sport)
            else:
                non_matching_sports.add(sport)
        
        print(f"\nMatching sports ({len(matching_sports)}):")
        for sport in sorted(list(matching_sports)):
            print(f"  - {sport}")
        
        print(f"\nNon-matching sports ({len(non_matching_sports)}):")
        for sport in sorted(list(non_matching_sports)):
            print(f"  - {sport}")

if __name__ == "__main__":
    check_sports_match()