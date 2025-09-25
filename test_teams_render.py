#!/usr/bin/env python3
"""
Test teams template rendering
"""

import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Team, Sport

def test_teams_render():
    """Test teams template rendering"""
    app = create_app()
    
    with app.app_context():
        print("=== TESTING TEAMS TEMPLATE RENDERING ===")
        
        # Simulate the teams route logic
        all_teams = Team.query.join(Sport).all()
        teams_ann = [{
            'team': t,
            'sport_name': t.sport.name if t.sport else 'Unknown',
        } for t in all_teams]
        
        selected_sport = None
        
        # Get unique sports
        sports_list = []
        for item in teams_ann:
            if item['sport_name'] not in sports_list:
                sports_list.append(item['sport_name'])
        
        print(f"Total teams: {len(teams_ann)}")
        print(f"Sports list: {sports_list}")
        print(f"Number of sports: {len(sports_list)}")
        print(f"Show filter: {len(sports_list) > 1}")
        
        # Simulate template rendering logic
        print("\nTemplate rendering simulation:")
        print("1. Teams section will be rendered (teams_ann is not empty)")
        print("2. Sport filter will NOT be rendered (only 1 sport)")
        print("3. Teams grid will be rendered with all teams")
        print("4. JavaScript will run but filterButtons will be empty")
        
        # Check if there's an issue with the team cards
        print("\nTeam card data attributes:")
        for i, item in enumerate(teams_ann[:3]):  # Show first 3
            print(f"  {i+1}. data-sport='{item['sport_name']}'")

if __name__ == "__main__":
    test_teams_render()