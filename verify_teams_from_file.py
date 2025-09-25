#!/usr/bin/env python3
"""
Script to verify teams added from s.txt file
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db, Team, Sport

def verify_teams():
    app = create_app()
    
    with app.app_context():
        # Get total count of teams
        total_teams = Team.query.count()
        print(f"Total teams in database: {total_teams}")
        
        # Show teams by sport
        sports = Sport.query.order_by(Sport.name).all()
        print(f"\nTeams by sport:")
        print("=" * 50)
        
        total_teams_count = 0
        for sport in sports:
            sport_teams = Team.query.filter_by(sport_id=sport.id).all()
            total_teams_count += len(sport_teams)
            print(f"{sport.name} ({sport.code}): {len(sport_teams)} teams")
            
            # Show first few teams as examples
            if len(sport_teams) > 0:
                print("  Examples:")
                for team in sport_teams[:3]:
                    print(f"    - {team.name} ({team.municipality}, {team.country})")
                if len(sport_teams) > 3:
                    print(f"    ... and {len(sport_teams) - 3} more")
                print()
        
        print(f"Total teams counted: {total_teams_count}")
        
        # Show some statistics
        print("\nMunicipality statistics:")
        print("=" * 30)
        
        # Get unique municipalities
        municipalities = db.session.query(Team.municipality).distinct().all()
        print(f"Total unique municipalities: {len(municipalities)}")
        
        # Show first 10 municipalities
        print("First 10 municipalities:")
        for mun in municipalities[:10]:
            print(f"  - {mun[0]}")
        if len(municipalities) > 10:
            print(f"  ... and {len(municipalities) - 10} more")
        
        # Show country statistics
        print("\nCountry statistics:")
        print("=" * 20)
        countries = db.session.query(Team.country).distinct().all()
        print(f"Total unique countries: {len(countries)}")
        for country in countries:
            print(f"  - {country[0]}")

if __name__ == "__main__":
    verify_teams()