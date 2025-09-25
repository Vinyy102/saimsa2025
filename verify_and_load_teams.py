#!/usr/bin/env python3
"""
Script to verify teams in database and load from s.txt if needed.
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app, db
from app.models import Team, Sport

def verify_and_load_teams():
    app = create_app()
    
    with app.app_context():
        # Check current teams
        current_teams = Team.query.all()
        print(f"Currently {len(current_teams)} teams in database")
        
        # If there are teams, ask user if they want to clear them
        if len(current_teams) > 0:
            print("Teams already exist in database.")
            print("First 5 teams:")
            for i, team in enumerate(current_teams[:5]):
                print(f"  {i+1}. {team.name} - {team.sport.name if team.sport else 'Unknown'}")
            
            # For now, we'll proceed without clearing (in a real scenario, we'd ask for user input)
            print("Proceeding with loading teams (duplicates will be skipped)...")
        
        # Get all available sports
        sports = Sport.query.all()
        sport_names = {sport.name.lower(): sport for sport in sports}
        print(f"\nFound {len(sports)} sports in database")
        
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
            
            print(f"Processing {len(lines)} lines from s.txt...")
            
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
                        # print(f"Warning: Sport '{sport_name}' not found in database. Skipping line {i+2}: {line}")
                        invalid_sports += 1
                        continue
                    
                    sport = sport_names[sport_key]
                    
                    # Create a unique team name by combining municipality and sport
                    # This is necessary because the database has a UNIQUE constraint on team names
                    unique_team_name = f"{municipality.strip()} - {sport.name}"
                    
                    # Check if team already exists for this sport
                    existing_team = Team.query.filter_by(
                        name=unique_team_name,
                        sport_id=sport.id
                    ).first()
                    
                    if existing_team:
                        # print(f"Info: Team '{unique_team_name}' already exists in {sport.name}. Skipping.")
                        duplicate_teams += 1
                        continue
                    
                    # Create the team
                    team = Team(
                        name=unique_team_name,
                        municipality=municipality.strip(),
                        country=country.strip() if country else None,
                        sport_id=sport.id
                    )
                    
                    db.session.add(team)
                    teams_added += 1
                    
                    # Print progress every 50 teams
                    if teams_added % 50 == 0:
                        print(f"Added {teams_added} teams so far...")
                    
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
                    
                # Show final count
                final_teams = Team.query.all()
                print(f"Total teams in database now: {len(final_teams)}")
                    
            except Exception as e:
                db.session.rollback()
                print(f"Error committing changes to database: {str(e)}")

if __name__ == "__main__":
    verify_and_load_teams()