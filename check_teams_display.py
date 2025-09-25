#!/usr/bin/env python3
"""
Check teams display in the application
"""

import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Team, Sport

def check_teams_display():
    """Check how teams are being displayed"""
    app = create_app()
    
    with app.app_context():
        print("=== TEAMS DISPLAY CHECK ===")
        total_teams = Team.query.count()
        print(f"Total teams in database: {total_teams}")
        
        # Get all sports
        sports = Sport.query.all()
        print(f"\nSports and team counts:")
        for sport in sports:
            team_count = Team.query.filter_by(sport_id=sport.id).count()
            print(f"  {sport.name} (ID: {sport.id}): {team_count} teams")
        
        # Check teams in detail
        print(f"\nDetailed team information:")
        teams = Team.query.all()
        for team in teams:
            print(f"  - {team.name} (ID: {team.id}, Sport ID: {team.sport_id})")
            
        # Check if there are teams with missing sport associations
        teams_without_sport = Team.query.filter(Team.sport_id.is_(None)).all()
        if teams_without_sport:
            print(f"\nTeams without sport association:")
            for team in teams_without_sport:
                print(f"  - {team.name} (ID: {team.id})")
        else:
            print(f"\nAll teams have sport associations")

if __name__ == "__main__":
    check_teams_display()