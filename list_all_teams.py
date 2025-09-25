#!/usr/bin/env python3
"""
Script to list all teams in the database
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import Team

def list_all_teams():
    app = create_app()
    
    with app.app_context():
        # Get all teams
        teams = Team.query.all()
        print(f"Total teams in database: {len(teams)}")
        
        if len(teams) > 0:
            print("\nAll teams:")
            print("=" * 50)
            for team in teams:
                print(f"{team.id}: {team.name} (Sport ID: {team.sport_id})")
                if team.municipality:
                    print(f"  Municipality: {team.municipality}")
                if team.country:
                    print(f"  Country: {team.country}")
                print()

if __name__ == "__main__":
    list_all_teams()