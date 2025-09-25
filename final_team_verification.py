#!/usr/bin/env python3
"""
Final verification script to confirm team counts match the requirements
"""
import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app
from app.models import Sport, Team

def final_verification():
    app = create_app()
    
    with app.app_context():
        print("SAIMSA 2025 - Final Team Count Verification")
        print("=" * 50)
        
        # Define the exact requirements
        requirements = {
            # 50 teams each
            'soccer': 50,
            'netball': 50,
            'snooker': 50,
            'snooker_doubles': 50,
            
            # 30 teams each
            'soccer_40plus': 30,
            'volleyball': 30,
            'volleyball_female': 30,
            'volleyball_mixed': 30,
            'darts': 30,
            'table_tennis_males': 30,
            'table_tennis_females': 30,
            'table_tennis_mixed': 30,
            
            # 10 teams each
            'lawn_tennis_females': 10,
            'lawn_tennis_males': 10,
            'lawn_tennis_mixed': 10,
            'ring_board': 10,
            'morabaraba': 10,
            
            # 7 teams each
            'chess': 7,
            'owela': 7
        }
        
        # Check each sport against requirements
        total_required = 0
        total_actual = 0
        
        print("Sport Requirements vs Actual Counts:")
        print("-" * 45)
        
        for sport_code, required_count in requirements.items():
            sport = Sport.query.filter_by(code=sport_code).first()
            if sport:
                actual_count = Team.query.filter_by(sport_id=sport.id).count()
                status = "✓" if actual_count >= required_count else "✗"
                print(f"{sport.name:25} | {required_count:2} req | {actual_count:3} act | {status}")
                total_required += required_count
                total_actual += actual_count
            else:
                print(f"{sport_code:25} | {required_count:2} req | N/A     | ✗ (Not found)")
        
        print("-" * 45)
        print(f"Total Required Teams: {total_required}")
        print(f"Total Actual Teams:   {total_actual}")
        print(f"Teams Added:          {total_actual - 54 - 54 - 50 - 51}")  # Subtracting initial teams
        
        # Check sports that should have zero teams
        print("\nSports with no teams (as expected):")
        zero_team_sports = ['netball_40plus', 'tug_of_war']
        for sport_code in zero_team_sports:
            sport = Sport.query.filter_by(code=sport_code).first()
            if sport:
                actual_count = Team.query.filter_by(sport_id=sport.id).count()
                print(f"{sport.name:25} : {actual_count} teams")

if __name__ == "__main__":
    final_verification()