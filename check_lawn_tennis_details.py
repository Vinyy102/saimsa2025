import sys
import os
from collections import defaultdict

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app, db
from app.models import Sport, Tournament, Match, Team

app = create_app()

with app.app_context():
    # Get lawn tennis sports
    lawn_sports = Sport.query.filter(Sport.code.like('%lawn_tennis_%')).all()
    
    print("Lawn Tennis Tournament Details:")
    print("=" * 50)
    
    for sport in lawn_sports:
        print(f"\n{sport.name}:")
        tournament = Tournament.query.filter_by(sport_id=sport.id).first()
        
        if tournament:
            print(f"  Tournament ID: {tournament.id}")
            print(f"  Status: {tournament.status}")
            
            # Get teams
            teams = Team.query.filter_by(sport_id=sport.id).all()
            print(f"  Teams: {len(teams)}")
            
            # Get matches
            matches = Match.query.filter_by(tournament_id=tournament.id).all()
            print(f"  Total matches: {len(matches)}")
            
            # Group matches by stage
            stage_counts = defaultdict(int)
            for match in matches:
                stage_counts[match.stage] += 1
            print(f"  Matches by stage: {dict(stage_counts)}")
            
            # Group matches by group
            group_matches = Match.query.filter_by(tournament_id=tournament.id, stage='group').all()
            groups = defaultdict(list)
            for match in group_matches:
                groups[match.group_name].append(match)
            
            print(f"  Groups: {len(groups)}")
            for group_name, group_matches in groups.items():
                # Get unique teams in this group
                team_ids = set()
                for match in group_matches:
                    if match.home_team_id:
                        team_ids.add(match.home_team_id)
                    if match.away_team_id:
                        team_ids.add(match.away_team_id)
                
                teams_in_group = Team.query.filter(Team.id.in_(list(team_ids))).all()
                print(f"    {group_name}: {len(teams_in_group)} teams, {len(group_matches)} matches")
        else:
            print("  No tournament found")