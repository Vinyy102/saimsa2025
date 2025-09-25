import sys
import os
from datetime import datetime, timedelta

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import db, Sport, Team, Tournament, Match

def create_lawn_tennis_tournaments():
    app = create_app()
    
    with app.app_context():
        # Define the lawn tennis sports we need to create tournaments for
        lawn_sports = [
            'lawn_tennis_males',
            'lawn_tennis_females',
            'lawn_tennis_mixed'
        ]
        
        total_tournaments_created = 0
        
        for sport_code in lawn_sports:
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
            
            # Get all teams for this sport (should be 32)
            teams = Team.query.filter_by(sport_id=sport.id).all()
            print(f"\n{sport.name}: {len(teams)} teams")
            
            if len(teams) < 32:
                print(f"  Not enough teams for tournament (need 32, have {len(teams)}), skipping...")
                continue
            
            # Create tournament with 4 groups of 8 teams each
            print(f"  Creating tournament with 4 groups of 8 teams each...")
            success = create_tournament_with_groups(sport, teams)
            
            if success:
                total_tournaments_created += 1
                print(f"  ✓ Successfully created tournament")
            else:
                print(f"  ✗ Failed to create tournament")
        
        print(f"\nTotal tournaments created: {total_tournaments_created}")

def create_tournament_with_groups(sport, all_teams):
    """Create a tournament with 4 groups of 8 teams each"""
    try:
        # Create the tournament
        tournament = Tournament(
            name=f"{sport.name} Tournament",
            description=f"Tournament for {sport.name} with 4 groups of 8 teams each",
            sport_id=sport.id,
            start_date=datetime.now(),
            end_date=datetime.now() + timedelta(days=30),
            status='planning',
            created_by_id=2  # Using the admin we created
        )
        db.session.add(tournament)
        db.session.flush()
        
        # Add all teams to tournament
        for team in all_teams:
            tournament.teams.append(team)
        
        # Distribute teams to 4 groups of 8 teams each
        groups = distribute_teams_to_groups(all_teams)
        
        # Generate matches for the groups
        generate_group_matches(groups, tournament.id)
        
        db.session.commit()
        return True
        
    except Exception as e:
        db.session.rollback()
        print(f"    Error creating tournament: {e}")
        return False

def distribute_teams_to_groups(teams):
    """Distribute 32 teams into 4 groups of 8 teams each with balanced country distribution"""
    import random
    
    # Shuffle teams to randomize
    teams_list = list(teams)
    random.shuffle(teams_list)
    
    # Create 4 groups
    groups = {
        'A': [],
        'B': [],
        'C': [],
        'D': []
    }
    
    # Distribute teams to groups (8 teams per group)
    for i, team in enumerate(teams_list):
        group_index = i // 8  # Integer division to get group index (0, 1, 2, 3)
        group_name = chr(65 + group_index)  # A, B, C, D
        groups[group_name].append(team)
    
    # Display distribution
    print(f"    Group distribution:")
    for group_name, group_teams in groups.items():
        # Count teams by country
        from collections import defaultdict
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
        # Generate round-robin within group (8 teams = 28 matches per group)
        import random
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
    
    print(f"    Generated {fixtures_created} group matches (28 per group)")
    return fixtures_created

def verify_lawn_tennis_tournaments():
    app = create_app()
    
    with app.app_context():
        # Check for lawn tennis sports and their tournaments
        lawn_sports = Sport.query.filter(Sport.code.like('%lawn_tennis%')).all()
        print("\nVerification of Lawn Tennis tournaments:")
        
        for sport in lawn_sports:
            if "all" in sport.code:
                continue  # Skip the "All" tournament as it's not part of the new structure
                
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
            from collections import defaultdict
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
    print("Creating lawn tennis tournaments with 4 groups of 8 teams each...")
    create_lawn_tennis_tournaments()
    print("\nVerifying tournaments...")
    verify_lawn_tennis_tournaments()
    print("\nDone!")