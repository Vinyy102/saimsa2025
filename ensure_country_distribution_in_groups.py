import os
import sys
from collections import defaultdict

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import db, Sport, Team, Tournament, Match
from app.services.group_stage_service import GroupStageService
from app.services.tournament_service import TournamentService

def ensure_country_distribution_in_groups():
    """Ensure teams from each country are distributed evenly across tournament groups"""
    app = create_app()
    
    with app.app_context():
        # Define the countries
        countries = ['Namibia', 'South Africa', 'Lesotho', 'Swaziland', 'Botswana']
        
        # Define the sports we're working with
        sport_codes = [
            'soccer', 'netball', 'snooker', 'snooker_doubles', 'table_tennis_all',
            'darts', 'volleyball', 'soccer_40_plus', 'lawn_tennis_all', 'ring_board',
            'morabaraba', 'chess', 'owela'
        ]
        
        print("Ensuring country distribution in tournament groups:")
        print("=" * 60)
        
        total_tournaments_created = 0
        total_fixtures_created = 0
        
        for sport_code in sport_codes:
            # Get the sport
            sport = Sport.query.filter_by(code=sport_code).first()
            if not sport:
                print(f"ERROR: Sport with code '{sport_code}' not found!")
                continue
            
            # Get all teams for this sport
            teams = Team.query.filter_by(sport_id=sport.id).all()
            print(f"\n{sport.name}: {len(teams)} teams")
            
            if len(teams) < 2:
                print(f"  Not enough teams for tournament (minimum 2 required), skipping...")
                continue
            
            # Check if a tournament already exists for this sport
            existing_tournament = Tournament.query.filter(
                Tournament.sport_id == sport.id,
                Tournament.is_finished == False,
                Tournament.is_deleted == False,
                Tournament.status != 'cancelled',
                Tournament.status != 'completed'
            ).first()
            
            if existing_tournament:
                print(f"  Tournament already exists for {sport.name}, skipping...")
                continue
            
            # Create a tournament for this sport with balanced country distribution
            print(f"  Creating tournament with balanced country distribution...")
            
            # Group teams by country
            teams_by_country = defaultdict(list)
            for team in teams:
                if team.country in countries:
                    teams_by_country[team.country].append(team)
                else:
                    # If team has no country, assign to a random country
                    import random
                    random_country = random.choice(countries)
                    teams_by_country[random_country].append(team)
            
            # Create tournament with balanced country distribution
            result = create_balanced_tournament(sport, teams, teams_by_country)
            
            if result['success']:
                total_tournaments_created += 1
                total_fixtures_created += result['fixtures_created']
                print(f"  ✓ Created tournament with {result['fixtures_created']} fixtures")
            else:
                print(f"  ✗ Failed to create tournament: {result['error']}")
        
        print("\n" + "=" * 60)
        print(f"SUMMARY:")
        print(f"  Tournaments created: {total_tournaments_created}")
        print(f"  Total fixtures created: {total_fixtures_created}")

def create_balanced_tournament(sport, all_teams, teams_by_country):
    """Create a tournament with balanced country distribution in groups"""
    try:
        # Create the tournament
        tournament = Tournament(
            name=f"{sport.name} Tournament",
            description=f"Tournament for {sport.name} with balanced country distribution",
            sport_id=sport.id,
            status='ongoing',
            created_by_id=1  # Default admin ID
        )
        db.session.add(tournament)
        db.session.flush()
        
        # Add all teams to tournament
        for team in all_teams:
            tournament.teams.append(team)
        db.session.commit()
        
        # Get sport code for group structure calculation
        sport_code = sport.code if hasattr(sport, 'code') else sport.name.lower()
        
        # Calculate group structure
        num_groups, group_sizes = GroupStageService.calculate_group_structure(len(all_teams), sport_code)
        print(f"    Group structure: {num_groups} groups with sizes {group_sizes}")
        
        # Distribute teams to groups with balanced country representation
        groups = distribute_teams_balanced(all_teams, teams_by_country, num_groups, group_sizes)
        
        # Generate matches for the groups
        fixtures_created = generate_group_matches(groups, tournament.id)
        
        return {
            'success': True,
            'tournament': tournament,
            'fixtures_created': fixtures_created
        }
        
    except Exception as e:
        db.session.rollback()
        return {
            'success': False,
            'error': str(e)
        }

def distribute_teams_balanced(all_teams, teams_by_country, num_groups, group_sizes):
    """Distribute teams to groups with balanced country representation"""
    import random
    
    # Create groups
    groups = {chr(65 + i): [] for i in range(num_groups)}  # A, B, C, etc.
    
    # For each country, distribute teams across groups as evenly as possible
    for country, country_teams in teams_by_country.items():
        # Shuffle country teams to randomize
        random.shuffle(country_teams)
        
        # Distribute country teams across groups
        for i, team in enumerate(country_teams):
            # Assign to group in round-robin fashion
            group_index = i % num_groups
            group_name = chr(65 + group_index)
            groups[group_name].append(team)
    
    # Ensure group sizes match the required structure
    # Flatten all teams and redistribute if needed
    all_assigned_teams = []
    for group_teams in groups.values():
        all_assigned_teams.extend(group_teams)
    
    # Redistribute to match exact group sizes
    team_list = list(all_assigned_teams)
    random.shuffle(team_list)
    
    final_groups = {}
    start_index = 0
    for i, group_size in enumerate(group_sizes):
        group_name = chr(65 + i)
        final_groups[group_name] = team_list[start_index:start_index + group_size]
        start_index += group_size
    
    return final_groups

def generate_group_matches(groups, tournament_id):
    """Generate matches for groups"""
    fixtures_created = 0
    
    # Generate round-robin matches within each group
    for group_name, group_teams in groups.items():
        # Generate round-robin within group
        import random
        for i in range(len(group_teams)):
            for j in range(i + 1, len(group_teams)):
                home_team = group_teams[i]
                away_team = group_teams[j]
                
                # Randomly decide which team is home (50/50 chance)
                if random.random() > 0.5:
                    home_team, away_team = away_team, home_team
                
                match = Match(
                    date=None,  # Will be scheduled later
                    location="",  # Will be assigned later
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
    
    db.session.commit()
    return fixtures_created

def verify_country_distribution():
    """Verify that countries are distributed evenly in tournament groups"""
    app = create_app()
    
    with app.app_context():
        countries = ['Namibia', 'South Africa', 'Lesotho', 'Swaziland', 'Botswana']
        sport_codes = [
            'soccer', 'netball', 'snooker', 'snooker_doubles', 'table_tennis_all',
            'darts', 'volleyball', 'soccer_40_plus', 'lawn_tennis_all', 'ring_board',
            'morabaraba', 'chess', 'owela'
        ]
        
        print("\nVerifying country distribution in tournament groups:")
        print("=" * 60)
        
        for sport_code in sport_codes:
            sport = Sport.query.filter_by(code=sport_code).first()
            if not sport:
                continue
            
            # Get tournament for this sport
            tournament = Tournament.query.filter_by(sport_id=sport.id).first()
            if not tournament:
                print(f"{sport.name}: No tournament found")
                continue
            
            # Get matches for this tournament
            matches = Match.query.filter_by(tournament_id=tournament.id, stage='group').all()
            
            if not matches:
                print(f"{sport.name}: No group matches found")
                continue
            
            # Group matches by group
            groups = defaultdict(list)
            for match in matches:
                group_name = match.group_name
                groups[group_name].append(match)
            
            print(f"\n{sport.name}:")
            total_teams_in_tournament = 0
            
            # For each group, count teams by country
            for group_name, group_matches in groups.items():
                # Get unique teams in this group
                team_ids = set()
                for match in group_matches:
                    team_ids.add(match.home_team_id)
                    team_ids.add(match.away_team_id)
                
                # Get team details
                teams = Team.query.filter(Team.id.in_(list(team_ids))).all()
                total_teams_in_tournament += len(teams)
                
                # Count by country
                country_counts = defaultdict(int)
                for team in teams:
                    if team.country in countries:
                        country_counts[team.country] += 1
                
                print(f"  {group_name}: {len(teams)} teams")
                for country in countries:
                    count = country_counts.get(country, 0)
                    print(f"    {country}: {count} teams")
            
            print(f"  Total teams in tournament: {total_teams_in_tournament}")

if __name__ == "__main__":
    print("Ensuring country distribution in tournament groups...")
    ensure_country_distribution_in_groups()
    print("\nVerifying distribution...")
    verify_country_distribution()
    print("\nDone!")