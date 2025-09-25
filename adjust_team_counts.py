import os
import sys

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import db, Sport, Team

def adjust_team_counts():
    """Adjust team counts to exactly match the requirements"""
    app = create_app()
    
    with app.app_context():
        # Define the exact sports and team counts we need
        required_sports = {
            'soccer': 50,
            'netball': 50,
            'snooker': 50,
            'snooker_doubles': 50,
            'table_tennis_all': 32,
            'darts': 32,
            'volleyball': 32,
            'soccer_40_plus': 32,
            'lawn_tennis_all': 10,  # 9-10 teams
            'ring_board': 10,       # 9-10 teams
            'morabaraba': 10,       # 9-10 teams
            'chess': 7,
            'owela': 7
        }
        
        print("Adjusting team counts for required sports:")
        print("=" * 50)
        
        total_adjusted = 0
        
        for sport_code, target_count in required_sports.items():
            # Get the sport
            sport = Sport.query.filter_by(code=sport_code).first()
            if not sport:
                print(f"ERROR: Sport with code '{sport_code}' not found!")
                continue
            
            # Get all teams for this sport
            teams = Team.query.filter_by(sport_id=sport.id).all()
            current_count = len(teams)
            
            if current_count == target_count:
                print(f"✓ {sport.name}: Already has {current_count} teams")
                continue
            elif current_count < target_count:
                print(f"! {sport.name}: Only has {current_count} teams, need {target_count} (will not add more)")
                # We won't add more teams in this script to avoid duplication
                continue
            else:  # current_count > target_count
                print(f"! {sport.name}: Has {current_count} teams, need {target_count} (will remove excess)")
                # Remove excess teams (keep the first target_count teams)
                teams_to_keep = teams[:target_count]
                teams_to_remove = teams[target_count:]
                
                for team in teams_to_remove:
                    db.session.delete(team)
                
                db.session.commit()
                print(f"  Removed {len(teams_to_remove)} excess teams")
                total_adjusted += len(teams_to_remove)
        
        print("=" * 50)
        if total_adjusted > 0:
            print(f"Adjusted {total_adjusted} teams across all sports.")
        else:
            print("No adjustments needed.")
        
        # Final verification
        print("\nFinal verification:")
        print("-" * 30)
        total_teams = 0
        for sport_code, target_count in required_sports.items():
            sport = Sport.query.filter_by(code=sport_code).first()
            if sport:
                teams = Team.query.filter_by(sport_id=sport.id).all()
                actual_count = len(teams)
                total_teams += actual_count
                status = "✓" if actual_count == target_count else "?"
                print(f"{status} {sport.name}: {actual_count}/{target_count} teams")
        
        print(f"\nTotal teams in required sports: {total_teams}")

if __name__ == "__main__":
    adjust_team_counts()