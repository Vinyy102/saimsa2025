#!/usr/bin/env python3
"""
Script to check if specific teams exist in the database.
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app, db
from app.models import Team, Sport

def check_specific_teams():
    app = create_app()
    
    with app.app_context():
        # List of teams to check
        teams_to_check = [
            "Johannesburg",
            "Cape Town", 
            "Durban",
            "Pretoria",
            "Port Elizabeth",
            "STEVE TSHWETE LOCAL MUN."
        ]
        
        print("Checking for specific teams in database:")
        for team_name in teams_to_check:
            # Check if team exists (exact match)
            team = Team.query.filter_by(name=team_name).first()
            if team:
                print(f"  ✓ Found: {team_name} - {team.sport.name if team.sport else 'Unknown'}")
            else:
                # Check for teams with similar names
                similar_teams = Team.query.filter(Team.name.ilike(f"%{team_name}%")).all()
                if similar_teams:
                    print(f"  ~ Similar to {team_name}:")
                    for similar_team in similar_teams:
                        print(f"    - {similar_team.name} - {similar_team.sport.name if similar_team.sport else 'Unknown'}")
                else:
                    print(f"  ✗ Not found: {team_name}")

if __name__ == "__main__":
    check_specific_teams()