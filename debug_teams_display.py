#!/usr/bin/env python3
"""
Debug teams display issue
"""

import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Team, Sport
from app.database_service import get_teams

def debug_teams_display():
    """Debug teams display issue"""
    app = create_app()
    
    with app.app_context():
        print("=== DEBUGGING TEAMS DISPLAY ISSUE ===")
        
        # Check total teams in database
        total_teams = Team.query.count()
        print(f"Total teams in database: {total_teams}")
        
        # Check teams with get_teams function (what the app uses)
        try:
            teams_from_get_teams = get_teams()
            print(f"Teams from get_teams(): {len(teams_from_get_teams)}")
        except Exception as e:
            print(f"Error with get_teams(): {e}")
            teams_from_get_teams = []
        
        # Check all teams with join
        all_teams = Team.query.join(Sport).all()
        print(f"Teams from Team.query.join(Sport).all(): {len(all_teams)}")
        
        # Check teams without join
        all_teams_no_join = Team.query.all()
        print(f"Teams from Team.query.all(): {len(all_teams_no_join)}")
        
        # Check if there's a selected sport in session
        with app.test_request_context():
            from flask import session
            # Simulate no sport selected
            session['selected_sport_id'] = None
            teams_no_sport = get_teams()
            print(f"Teams with no sport selected: {len(teams_no_sport)}")
            
            # Simulate soccer sport selected (ID 1)
            session['selected_sport_id'] = 1
            teams_with_sport = get_teams()
            print(f"Teams with soccer sport selected: {len(teams_with_sport)}")
        
        # Check team details
        print(f"\nTeam details:")
        for team in all_teams_no_join[:5]:  # Show first 5 teams
            print(f"  - {team.name} (ID: {team.id}, Sport ID: {team.sport_id})")
            if team.sport:
                print(f"    Sport: {team.sport.name}")
            else:
                print(f"    Sport: None")

if __name__ == "__main__":
    debug_teams_display()