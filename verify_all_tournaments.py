import sys
import os
from collections import defaultdict

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import Sport, Team, Tournament, Match

app = create_app()

def verify_all_tournaments():
    with app.app_context():
        # Check all tournaments
        sports_to_check = ['soccer', 'netball', 'snooker', 'snooker_doubles']
        print("Verification of all tournaments:")
        print("=" * 50)
        
        total_matches = 0
        
        for sport_code in sports_to_check:
            sport = Sport.query.filter_by(code=sport_code).first()
            if not sport:
                print(f"  Sport with code '{sport_code}' not found")
                continue
                
            tournament = Tournament.query.filter_by(sport_id=sport.id).first()
            if not tournament:
                print(f"  {sport.name}: No tournament found")
                continue
            
            # Get teams in tournament
            teams = tournament.teams
            print(f"\n{sport.name}: {len(teams)} teams")
            
            # Get group matches
            group_matches = Match.query.filter_by(tournament_id=tournament.id, stage='group').all()
            print(f"  Group matches: {len(group_matches)}")
            total_matches += len(group_matches)
            
            # Group matches by group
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
                print(f"    {group_name}: {len(teams_in_group)} teams, {len(matches)} matches")
        
        print(f"\nTotal group matches across all tournaments: {total_matches}")

if __name__ == "__main__":
    verify_all_tournaments()