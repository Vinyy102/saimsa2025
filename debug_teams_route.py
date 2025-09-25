#!/usr/bin/env python3
"""
Debug the teams route to see what data is being passed to the template
"""

import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Team, Sport

def debug_teams_route():
    """Debug the teams route logic"""
    app = create_app()
    
    with app.app_context():
        print("=== DEBUGGING TEAMS ROUTE LOGIC ===")
        
        # Simulate the teams route logic
        print("Executing: all_teams = Team.query.join(Sport).all()")
        all_teams = Team.query.join(Sport).all()
        print(f"Result: {len(all_teams)} teams")
        
        print("\nTeam details:")
        for i, team in enumerate(all_teams):
            print(f"  {i+1}. {team.name} (ID: {team.id}, Sport ID: {team.sport_id})")
            if team.sport:
                print(f"     Sport: {team.sport.name}")
            else:
                print(f"     Sport: None")
        
        print("\nCreating teams_ann array:")
        teams_ann = [{
            'team': t,
            'sport_name': t.sport.name if t.sport else 'Unknown',
        } for t in all_teams]
        
        print(f"teams_ann length: {len(teams_ann)}")
        print("teams_ann content:")
        for i, item in enumerate(teams_ann):
            print(f"  {i+1}. Team: {item['team'].name}, Sport: {item['sport_name']}")
        
        # Check if there are any duplicate sport names
        sport_names = [item['sport_name'] for item in teams_ann]
        unique_sports = list(set(sport_names))
        print(f"\nUnique sports: {unique_sports}")
        
        # Check if there are any teams with 'Unknown' sport
        unknown_sport_teams = [item for item in teams_ann if item['sport_name'] == 'Unknown']
        print(f"Teams with unknown sport: {len(unknown_sport_teams)}")

if __name__ == "__main__":
    debug_teams_route()