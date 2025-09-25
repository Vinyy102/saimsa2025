#!/usr/bin/env python3
"""
Test script to load a few teams from s.txt file into the database.
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app, db
from app.models import Team, Sport

def load_teams_test():
    app = create_app()
    
    with app.app_context():
        # Get all available sports
        sports = Sport.query.all()
        sport_names = {sport.name.lower(): sport for sport in sports}
        print(f"Found {len(sports)} sports in database")
        
        # Read the s.txt file
        file_path = os.path.join(os.path.dirname(__file__), 's.txt')
        
        if not os.path.exists(file_path):
            print(f"Error: File {file_path} not found.")
            return
        
        teams_added = 0
        teams_skipped = 0
        duplicate_teams = 0
        invalid_sports = 0
        
        with open(file_path, 'r', encoding='utf-8') as file:
            lines = file.readlines()
            
            # Skip the header line
            if lines and lines[0].startswith('Municipality'):
                lines = lines[1:]
            
            # Process only first 20 lines for testing
            lines = lines[:20]
            print(f"Processing first {len(lines)} lines from s.txt for testing...")
            
            for i, line in enumerate(lines):
                line = line.strip()
                if not line:
                    continue
                    
                try:
                    # Split by tab
                    parts = line.split('\t')
                    if len(parts) != 3:
                        print(f"Warning: Line {i+2} has incorrect format: {line}")
                        teams_skipped += 1
                        continue
                    
                    municipality, sport_name, country = parts
                    
                    # Validate data
                    if not municipality or not sport_name:
                        print(f"Warning: Line {i+2} missing municipality or sport: {line}")
                        teams_skipped += 1
                        continue
                    
                    # Check if sport exists (case insensitive)
                    sport_key = sport_name.strip().lower()
                    if sport_key not in sport_names:
                        print(f"Warning: Sport '{sport_name}' not found in database. Skipping line {i+2}: {line}")
                        invalid_sports += 1
                        continue
                    
                    sport = sport_names[sport_key]
                    
                    # Use municipality as team name (same as Excel upload)
                    team_name = municipality.strip()
                    
                    # Check if team already exists for this sport
                    existing_team = Team.query.filter_by(
                        name=team_name,
                        sport_id=sport.id
                    ).first()
                    
                    if existing_team:
                        print(f"Info: Team '{team_name}' already exists in {sport.name}. Skipping.")
                        duplicate_teams += 1
                        continue
                    
                    # Create the team
                    team = Team(
                        name=team_name,
                        municipality=municipality.strip(),
                        country=country.strip() if country else None,
                        sport_id=sport.id
                    )
                    
                    db.session.add(team)
                    teams_added += 1
                    print(f"Added team: {team_name} for sport: {sport.name} in country: {country}")
                    
                except Exception as e:
                    print(f"Error processing line {i+2}: {line}")
                    print(f"Error: {str(e)}")
                    teams_skipped += 1
                    continue
            
            # Commit all changes
            try:
                db.session.commit()
                print(f"\nSuccessfully added {teams_added} teams to the database.")
                if duplicate_teams > 0:
                    print(f"Skipped {duplicate_teams} duplicate teams.")
                if invalid_sports > 0:
                    print(f"Skipped {invalid_sports} entries with invalid sports.")
                if teams_skipped > 0:
                    print(f"Skipped {teams_skipped} lines due to errors.")
                    
            except Exception as e:
                db.session.rollback()
                print(f"Error committing changes to database: {str(e)}")

if __name__ == "__main__":
    load_teams_test()