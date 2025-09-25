import os
import sys

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import db, Sport, Team, Tournament, Match

def check_existing_tournaments_and_matches():
    """Check what tournaments and matches exist in the database"""
    app = create_app()
    
    with app.app_context():
        print("Checking existing tournaments and matches:")
        print("=" * 50)
        
        # Get all tournaments
        tournaments = Tournament.query.all()
        print(f"Total tournaments: {len(tournaments)}")
        
        if not tournaments:
            print("No tournaments found in database.")
            return
        
        for tournament in tournaments:
            sport = Sport.query.get(tournament.sport_id)
            sport_name = sport.name if sport else "Unknown Sport"
            
            print(f"\nTournament: {tournament.name}")
            print(f"  Sport: {sport_name}")
            print(f"  Status: {tournament.status}")
            print(f"  Created by ID: {tournament.created_by_id}")
            
            # Count matches for this tournament
            total_matches = Match.query.filter_by(tournament_id=tournament.id).count()
            group_matches = Match.query.filter_by(tournament_id=tournament.id, stage='group').count()
            knockout_matches = Match.query.filter_by(tournament_id=tournament.id, stage='knockout').count()
            scheduled_matches = Match.query.filter_by(tournament_id=tournament.id, status='scheduled').count()
            completed_matches = Match.query.filter_by(tournament_id=tournament.id, status='completed').count()
            
            print(f"  Total matches: {total_matches}")
            print(f"  Group stage matches: {group_matches}")
            print(f"  Knockout matches: {knockout_matches}")
            print(f"  Scheduled matches: {scheduled_matches}")
            print(f"  Completed matches: {completed_matches}")
            
            # Get teams in this tournament
            teams = tournament.teams
            print(f"  Teams in tournament: {len(teams)}")
            
            if teams:
                # Show first few teams
                print("  First 5 teams:")
                for i, team in enumerate(teams[:5]):
                    print(f"    {i+1}. {team.name} ({team.country})")
                if len(teams) > 5:
                    print(f"    ... and {len(teams) - 5} more teams")
        
        # Check for matches not associated with tournaments
        orphan_matches = Match.query.filter(Match.tournament_id.is_(None)).count()
        print(f"\nOrphan matches (not in any tournament): {orphan_matches}")
        
        # Check total matches in database
        total_matches = Match.query.count()
        print(f"Total matches in database: {total_matches}")

if __name__ == "__main__":
    check_existing_tournaments_and_matches()