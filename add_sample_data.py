"""
Example script showing how to add specific teams, countries, and sports to the SAIMSA database.
This is an example - modify the data according to your requirements.
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db, Sport, Team

def add_sample_sports():
    """Add sample sports to the database"""
    app = create_app()
    
    with app.app_context():
        # Define new sports to add (code, name, description)
        new_sports = [
            # Example sports - modify as needed
            ('basketball', 'Basketball', 'Basketball sport'),
            ('tennis', 'Tennis', 'Tennis game'),
            ('cricket', 'Cricket', 'Cricket sport'),
        ]
        
        added_sports = []
        for code, name, description in new_sports:
            # Check if sport already exists
            existing_sport = Sport.query.filter_by(code=code).first()
            if existing_sport:
                print(f"Sport with code '{code}' already exists: {existing_sport.name}")
                continue
            
            # Create new sport
            sport = Sport(code=code, name=name, description=description)
            db.session.add(sport)
            added_sports.append(sport)
            print(f"Added sport: {name} (code: {code})")
        
        if added_sports:
            db.session.commit()
            print(f"Successfully added {len(added_sports)} new sports")
        else:
            print("No new sports to add")

def add_sample_teams_with_municipality_country_sport():
    """Add sample teams with their municipality, country, and sport"""
    app = create_app()
    
    with app.app_context():
        # Get all existing sports
        sports = Sport.query.all()
        sport_dict = {sport.code: sport for sport in sports}
        
        print("Available sports:")
        for code, sport in sport_dict.items():
            print(f"  - {code}: {sport.name}")
        
        # Define teams to add with their sport codes, municipality, and country
        # Format: (sport_code, team_name, coach_name, municipality, country)
        teams_to_add = [
            # Example teams - modify as needed
            ('soccer', 'Lions FC', 'John Coach', 'Johannesburg', 'South Africa'),
            ('soccer', 'Elephants FC', 'Mike Coach', 'Harare', 'Zimbabwe'),
            ('netball', 'Queens Team', 'Sarah Coach', 'Gaborone', 'Botswana'),
            ('netball', 'Stars Team', 'Lisa Coach', 'Windhoek', 'Namibia'),
            ('basketball', 'Eagles Basketball', 'David Coach', 'Nairobi', 'Kenya'),
            ('tennis', 'Rackets Club', 'Tom Coach', 'Maputo', 'Mozambique'),
        ]
        
        added_teams = []
        for sport_code, team_name, coach_name, municipality, country in teams_to_add:
            # Check if sport exists
            if sport_code not in sport_dict:
                print(f"Sport with code '{sport_code}' not found. Skipping team: {team_name}")
                continue
            
            # Get the sport
            sport = sport_dict[sport_code]
            
            # Check if team already exists
            existing_team = Team.query.filter_by(name=team_name, sport_id=sport.id).first()
            if existing_team:
                print(f"Team '{team_name}' already exists in sport '{sport.name}'")
                continue
            
            # Create new team with municipality and country
            team = Team(
                name=team_name,
                coach=coach_name,
                municipality=municipality,
                country=country,
                sport_id=sport.id
            )
            db.session.add(team)
            added_teams.append(team)
            print(f"Added team: {team_name} (sport: {sport.name}, municipality: {municipality}, country: {country})")
        
        if added_teams:
            db.session.commit()
            print(f"Successfully added {len(added_teams)} new teams")
        else:
            print("No new teams to add")

def main():
    """Main function to add data to the database"""
    print("SAIMSA Database Population Script - Sample Data")
    print("=" * 50)
    
    # Add sports first
    print("\n1. Adding Sample Sports...")
    add_sample_sports()
    
    # Then add teams with municipality, country, and sport
    print("\n2. Adding Sample Teams with Municipality, Country, and Sport...")
    add_sample_teams_with_municipality_country_sport()
    
    print("\nDatabase population completed!")

if __name__ == "__main__":
    main()