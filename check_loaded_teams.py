#!/usr/bin/env python3
"""
Script to check what teams were actually loaded and their sports.
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app, db
from app.models import Team, Sport

def check_loaded_teams():
    app = create_app()
    
    with app.app_context():
        # Get all teams
        teams = Team.query.all()
        print(f"Total teams in database: {len(teams)}")
        
        # Group teams by sport
        teams_by_sport = {}
        for team in teams:
            sport_name = team.sport.name if team.sport else "Unknown"
            if sport_name not in teams_by_sport:
                teams_by_sport[sport_name] = []
            teams_by_sport[sport_name].append(team)
        
        # Show teams by sport
        for sport_name, sport_teams in teams_by_sport.items():
            print(f"\n{sport_name} ({len(sport_teams)} teams):")
            for i, team in enumerate(sport_teams[:10]):  # Show first 10 teams
                print(f"  {i+1}. {team.name}")
            if len(sport_teams) > 10:
                print(f"  ... and {len(sport_teams) - 10} more")

if __name__ == "__main__":
    check_loaded_teams()