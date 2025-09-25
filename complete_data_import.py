#!/usr/bin/env python3
"""
Complete script to import all sports and teams from s.txt file
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db, Sport, Team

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
                continue
    
    return sorted(sports)

def add_all_sports():
    """Add all sports from the file to the database"""
    app = create_app()
    
    with app.app_context():
        # Get unique sports from file
        sports_list = get_unique_sports_from_file()
        print(f"Found {len(sports_list)} unique sports in s.txt file")
        
        # Add sports to database
        added_count = 0
        
        for sport_name in sports_list:
            # Create a code from the name
            # Convert to lowercase and replace spaces/special chars with underscores
            code = sport_name.lower().replace(' ', '_').replace('/', '_').replace('(', '').replace(')', '').replace('+', '_plus').replace('-', '_')
            
            # Check if sport already exists by name or code
            existing_sport = Sport.query.filter(
                (Sport.name == sport_name) | (Sport.code == code)
            ).first()
            
            if existing_sport:
                print(f"✓ Sport '{sport_name}' already exists")
                continue
            
            # Add the sport
            sport = Sport(name=sport_name, code=code, description=f"{sport_name} sport")
            db.session.add(sport)
            print(f"✓ Added sport '{sport_name}' with code '{code}'")
            added_count += 1
        
        # Commit changes
        try:
            db.session.commit()
            print(f"\nSuccessfully added {added_count} new sports to the database!")
            
            # Show all sports in database
            all_sports = Sport.query.order_by(Sport.name).all()
            print(f"Total sports in database: {len(all_sports)}")
                
        except Exception as e:
            db.session.rollback()
            print(f"Error adding sports to database: {str(e)}")
            return False
            
        return True

def add_all_teams():
    """Add all teams from the file to the database"""
    app = create_app()
    
    with app.app_context():
        # Get all sports
        sports = Sport.query.all()
        sport_dict = {sport.name: sport for sport in sports}
        print(f"Found {len(sports)} sports in database")
        
        # Read the s.txt file
        file_path = 's.txt'
        
        if not os.path.exists(file_path):
            print(f"Error: File {file_path} not found.")
            return False
        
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
                        teams_skipped += 1
                        continue
                    
                    municipality, sport_name, country = parts
                    
                    # Validate data
                    if not municipality or not sport_name:
                        teams_skipped += 1
                        continue
                    
                    # Check if sport exists
                    if sport_name.strip() not in sport_dict:
                        invalid_sports += 1
                        continue
                    
                    sport = sport_dict[sport_name.strip()]
                    
                    # Create a unique team name by combining municipality and sport
                    unique_team_name = f"{municipality.strip()} - {sport.name}"
                    
                    # Check if team already exists for this sport
                    existing_team = Team.query.filter_by(
                        name=unique_team_name,
                        sport_id=sport.id
                    ).first()
                    
                    if existing_team:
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
                return False
                
        return True

def verify_import():
    """Verify the import was successful"""
    app = create_app()
    
    with app.app_context():
        # Get total counts
        total_sports = Sport.query.count()
        total_teams = Team.query.count()
        
        print(f"\nImport Verification:")
        print(f"===================")
        print(f"Total sports: {total_sports}")
        print(f"Total teams: {total_teams}")
        
        # Show sample teams
        teams = Team.query.limit(10).all()
        print(f"\nSample teams:")
        for team in teams:
            sport = Sport.query.get(team.sport_id)
            sport_name = sport.name if sport else "Unknown"
            print(f"  - {team.name} ({sport_name})")

def main():
    """Main function to run the complete import"""
    print("Starting complete data import from s.txt...")
    print("=" * 50)
    
    # Add sports
    print("Step 1: Adding sports...")
    if not add_all_sports():
        print("Failed to add sports. Exiting.")
        return 1
    
    # Add teams
    print("\nStep 2: Adding teams...")
    if not add_all_teams():
        print("Failed to add teams. Exiting.")
        return 1
    
    # Verify
    print("\nStep 3: Verifying import...")
    verify_import()
    
    print("\nData import completed successfully!")
    return 0

if __name__ == "__main__":
    exit(main())