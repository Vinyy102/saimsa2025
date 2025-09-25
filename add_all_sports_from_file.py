#!/usr/bin/env python3
"""
Script to add all sports mentioned in s.txt file to the database
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db, Sport

def get_unique_sports_from_file():
    """Extract all unique sports from the s.txt file"""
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
                    sports.add(sport_name.strip().upper())  # Convert to uppercase for consistency
            except Exception as e:
                print(f"Error processing line: {line}")
                continue
    
    return sorted(sports)

def add_sports_to_database():
    """Add all required sports to the database"""
    app = create_app()
    
    with app.app_context():
        # Get unique sports from file
        sports_list = get_unique_sports_from_file()
        print(f"Found {len(sports_list)} unique sports in s.txt file:")
        for sport in sports_list:
            print(f"  - {sport}")
        
        # Sports that need special handling (already exist or need specific codes)
        existing_sports = {
            'SOCCER': 'soccer',
            'NETBALL': 'netball'
        }
        
        # Add sports to database
        added_count = 0
        skipped_count = 0
        
        for sport_name in sports_list:
            # Check if it's an existing sport
            if sport_name in existing_sports:
                # Check if it already exists
                existing_sport = Sport.query.filter_by(name=sport_name).first()
                if existing_sport:
                    print(f"✓ Sport '{sport_name}' already exists (code: {existing_sport.code})")
                    skipped_count += 1
                else:
                    # Add with specific code
                    code = existing_sports[sport_name]
                    sport = Sport(name=sport_name, code=code, description=f"{sport_name} sport")
                    db.session.add(sport)
                    print(f"✓ Added sport '{sport_name}' with code '{code}'")
                    added_count += 1
                continue
            
            # For other sports, create a code from the name
            # Convert to lowercase and replace spaces/special chars with underscores
            code = sport_name.lower().replace(' ', '_').replace('/', '_').replace('(', '').replace(')', '').replace('+', '_plus')
            
            # Check if sport already exists
            existing_sport = Sport.query.filter_by(name=sport_name).first()
            if existing_sport:
                print(f"✓ Sport '{sport_name}' already exists (code: {existing_sport.code})")
                skipped_count += 1
                continue
            
            # Check if code already exists
            existing_code = Sport.query.filter_by(code=code).first()
            if existing_code:
                # Generate a unique code
                counter = 1
                original_code = code
                while Sport.query.filter_by(code=code).first():
                    code = f"{original_code}_{counter}"
                    counter += 1
            
            # Add the sport
            sport = Sport(name=sport_name, code=code, description=f"{sport_name} sport")
            db.session.add(sport)
            print(f"✓ Added sport '{sport_name}' with code '{code}'")
            added_count += 1
        
        # Commit changes
        try:
            db.session.commit()
            print(f"\nSuccessfully added {added_count} new sports to the database!")
            if skipped_count > 0:
                print(f"Skipped {skipped_count} existing sports.")
            
            # Show all sports in database
            all_sports = Sport.query.order_by(Sport.name).all()
            print(f"\nCurrent sports in database ({len(all_sports)} total):")
            for sport in all_sports:
                print(f"  - {sport.name} (code: {sport.code})")
                
        except Exception as e:
            db.session.rollback()
            print(f"Error adding sports to database: {str(e)}")

if __name__ == "__main__":
    add_sports_to_database()