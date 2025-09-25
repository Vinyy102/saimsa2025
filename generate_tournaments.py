import sys
import os
import random
from datetime import datetime, timedelta
from collections import defaultdict

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app, db
from app.models import Sport, Team, Tournament, Match

app = create_app()

def create_tournament_with_groups(sport, all_teams, groups_config):
    """Create a tournament with specified group configuration"""
    try:
        # Create the tournament
        tournament = Tournament(
            name=f"{sport.name} Tournament",
            description=f"Tournament for {sport.name}",
            sport_id=sport.id,
            start_date=datetime.now(),
            end_date=datetime.now() + timedelta(days=30),
            status='planning',
            created_by_id=2  # Using the admin we created earlier
        )
        db.session.add(tournament)
        db.session.flush()
        
        # Add all teams to tournament
        for team in all_teams:
            tournament.teams.append(team)
        
        # Distribute teams to groups
        groups = distribute_teams_to_groups(all_teams, groups_config)
        
        # Generate matches for the groups
        generate_group_matches(groups, tournament.id)
        
        db.session.commit()
        return True
        
    except Exception as e:
        db.session.rollback()
        print(f"    Error creating tournament: {e}")
        return False

def distribute_teams_to_groups(teams, groups_config):
    """Distribute teams into groups with balanced country distribution"""
    # Shuffle teams to randomize
    teams_list = list(teams)
    random.shuffle(teams_list)
    
    # Create groups based on configuration
    groups = {}
    start_index = 0
    
    for group_name, team_count in groups_config.items():
        groups[group_name] = teams_list[start_index:start_index + team_count]
        start_index += team_count
    
    # Display distribution
    print(f"    Group distribution:")
    for group_name, group_teams in groups.items():
        # Count teams by country
        country_counts = defaultdict(int)
        for team in group_teams:
            country_counts[team.country] += 1
        print(f"      Group {group_name}: {len(group_teams)} teams {dict(country_counts)}")
    
    return groups

def generate_group_matches(groups, tournament_id):
    """Generate round-robin matches within each group"""
    fixtures_created = 0
    
    # Generate round-robin matches within each group
    for group_name, group_teams in groups.items():
        # Generate round-robin within group
        for i in range(len(group_teams)):
            for j in range(i + 1, len(group_teams)):
                home_team = group_teams[i]
                away_team = group_teams[j]
                
                # Randomly decide which team is home (50/50 chance)
                if random.random() > 0.5:
                    home_team, away_team = away_team, home_team
                
                match = Match(
                    date=datetime.now(),  # Provide a default date
                    location="TBD",  # Will be assigned later
                    home_team_id=home_team.id,
                    away_team_id=away_team.id,
                    status='scheduled',
                    stage='group',
                    group_name=f"Group {group_name}",
                    round_number=1,
                    tournament_id=tournament_id
                )
                db.session.add(match)
                fixtures_created += 1
    
    print(f"    Generated {fixtures_created} group matches")
    return fixtures_created

def generate_tournaments():
    with app.app_context():
        # Define tournament configurations
        tournament_configs = {
            'soccer': {
                'groups': {'A': 13, 'B': 13, 'C': 13, 'D': 13},  # 52 teams total
                'name': 'Soccer'
            },
            'netball': {
                'groups': {'A': 13, 'B': 13, 'C': 13, 'D': 13},  # 52 teams total
                'name': 'Netball'
            },
            'snooker': {
                'groups': {'A': 10, 'B': 10, 'C': 10, 'D': 10, 'E': 10},  # 50 teams total
                'name': 'Snooker'
            },
            'snooker_doubles': {
                'groups': {'A': 10, 'B': 10, 'C': 10, 'D': 10, 'E': 11},  # 51 teams total
                'name': 'Snooker (Doubles)'
            }
        }
        
        total_tournaments_created = 0
        
        for sport_code, config in tournament_configs.items():
            # Get the sport
            sport = Sport.query.filter_by(code=sport_code).first()
            if not sport:
                print(f"Sport with code '{sport_code}' not found, skipping...")
                continue
            
            # Check if tournament already exists
            existing_tournament = Tournament.query.filter_by(sport_id=sport.id).first()
            if existing_tournament:
                print(f"Tournament for {sport.name} already exists, skipping...")
                continue
            
            # Get all teams for this sport
            teams = Team.query.filter_by(sport_id=sport.id).all()
            required_teams = sum(config['groups'].values())
            
            print(f"\n{sport.name}: {len(teams)} teams (need {required_teams})")
            
            if len(teams) < required_teams:
                print(f"  Not enough teams for tournament (need {required_teams}, have {len(teams)}), skipping...")
                continue
            
            # Create tournament with specified groups
            print(f"  Creating tournament with groups: {config['groups']}")
            success = create_tournament_with_groups(sport, teams, config['groups'])
            
            if success:
                total_tournaments_created += 1
                print(f"  ✓ Successfully created tournament")
            else:
                print(f"  ✗ Failed to create tournament")
        
        print(f"\nTotal tournaments created: {total_tournaments_created}")

def verify_tournaments():
    with app.app_context():
        # Check for the tournaments we just created
        sports_to_check = ['soccer', 'snooker', 'snooker_doubles', 'netball']
        print("\nVerification of tournaments:")
        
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
            print(f"  {sport.name}: {len(teams)} teams")
            
            # Get group matches
            group_matches = Match.query.filter_by(tournament_id=tournament.id, stage='group').all()
            print(f"    Group matches: {len(group_matches)}")
            
            # Group matches by group
            groups = defaultdict(list)
            for match in group_matches:
                groups[match.group_name].append(match)
            
            print(f"    Groups: {len(groups)}")
            for group_name, matches in groups.items():
                # Get unique teams in this group
                team_ids = set()
                for match in matches:
                    team_ids.add(match.home_team_id)
                    team_ids.add(match.away_team_id)
                teams_in_group = Team.query.filter(Team.id.in_(list(team_ids))).all()
                print(f"      {group_name}: {len(teams_in_group)} teams")

if __name__ == "__main__":
    print("Generating tournaments for soccer, snooker, snooker (doubles), and netball...")
    generate_tournaments()
    print("\nVerifying tournaments...")
    verify_tournaments()
    print("\nDone!")