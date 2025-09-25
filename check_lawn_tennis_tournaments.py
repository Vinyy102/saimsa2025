import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import db, Sport, Tournament, Team, Match

def check_lawn_tennis_tournaments():
    app = create_app()
    
    with app.app_context():
        # Check for lawn tennis sports and their tournaments
        lawn_sports = Sport.query.filter(Sport.code.like('%lawn_tennis%')).all()
        print("Lawn Tennis tournaments:")
        
        for sport in lawn_sports:
            print(f"\n{sport.name} ({sport.code}):")
            
            # Get tournament for this sport
            tournament = Tournament.query.filter_by(sport_id=sport.id).first()
            if not tournament:
                print("  No tournament found")
                continue
            
            # Get teams in this tournament
            teams = tournament.teams
            print(f"  Teams in tournament: {len(teams)}")
            
            # Get group matches
            group_matches = Match.query.filter_by(tournament_id=tournament.id, stage='group').all()
            print(f"  Group matches: {len(group_matches)}")
            
            if group_matches:
                # Group matches by group
                from collections import defaultdict
                groups = defaultdict(list)
                for match in group_matches:
                    groups[match.group_name].append(match)
                
                print(f"  Groups: {len(groups)}")
                for group_name, matches in groups.items():
                    # Get unique teams in this group
                    team_ids = set()
                    for match in matches:
                        team_ids.add(match.home_team_id)
                        team_ids.add(match.away_team_id)
                    teams_in_group = Team.query.filter(Team.id.in_(list(team_ids))).all()
                    print(f"    {group_name}: {len(teams_in_group)} teams")

if __name__ == "__main__":
    check_lawn_tennis_tournaments()