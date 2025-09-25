import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app, db
from app.models import Sport, Team

def recreate_all_teams():
    app = create_app()
    
    with app.app_context():
        # Countries to distribute teams across
        countries = ['Namibia', 'South Africa', 'Lesotho', 'Swaziland', 'Botswana']
        
        # Define team counts for each sport
        sport_configs = {
            'soccer': {
                'team_count': 54,
                'name': 'Soccer'
            },
            'netball': {
                'team_count': 54,
                'name': 'Netball'
            },
            'snooker': {
                'team_count': 50,
                'name': 'Snooker'
            },
            'snooker_doubles': {
                'team_count': 51,
                'name': 'Snooker (Doubles)'
            }
        }
        
        total_teams_added = 0
        
        for sport_code, config in sport_configs.items():
            # Get the sport
            sport = Sport.query.filter_by(code=sport_code).first()
            if not sport:
                print(f"Sport with code '{sport_code}' not found, skipping...")
                continue
            
            # Check existing teams
            existing_teams = Team.query.filter_by(sport_id=sport.id).all()
            print(f"\n{sport.name}: {len(existing_teams)} existing teams")
            
            # If we have teams, skip (to avoid duplicates)
            if len(existing_teams) > 0:
                print(f"  Teams already exist for {sport.name}, skipping...")
                continue
            
            # Add teams if needed
            teams_needed = config['team_count']
            if teams_needed > 0:
                print(f"  Adding {teams_needed} teams...")
                
                for i in range(teams_needed):
                    # Generate team name
                    team_name = f"{sport.name} Team {i+1}"
                    
                    # Assign coach
                    coach_name = f"Coach {i+1}"
                    
                    # Assign country (round-robin)
                    country = countries[i % len(countries)]
                    
                    # Create team
                    team = Team(
                        name=team_name,
                        coach=coach_name,
                        sport_id=sport.id,
                        country=country
                    )
                    db.session.add(team)
                    total_teams_added += 1
                
                db.session.commit()
                print(f"  ✓ Added {teams_needed} teams to {sport.name}")
            else:
                print(f"  No teams needed for {sport.name}")
        
        print(f"\nTotal teams added: {total_teams_added}")

if __name__ == "__main__":
    print("Recreating teams for all sports...")
    recreate_all_teams()
    print("Done!")