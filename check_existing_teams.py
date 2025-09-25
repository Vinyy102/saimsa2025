#!/usr/bin/env python3
"""
Script to check existing teams in the database
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db, Team, Sport

def check_existing_teams():
    app = create_app()
    
    with app.app_context():
        # Get all teams
        teams = Team.query.all()
        print(f"Total teams in database: {len(teams)}")
        
        if len(teams) > 0:
            print("\nAll teams in database:")
            print("=" * 50)
            for team in teams:
                sport = Sport.query.get(team.sport_id)
                sport_name = sport.name if sport else "Unknown"
                print(f"- {team.name}")
                print(f"  Municipality: {team.municipality}")
                print(f"  Country: {team.country}")
                print(f"  Sport: {sport_name}")
                print()

if __name__ == "__main__":
    check_existing_teams()