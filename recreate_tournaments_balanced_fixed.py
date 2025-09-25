import os
import sys
from collections import defaultdict
from datetime import datetime, timedelta

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import db, Sport, Team, Tournament, Match

def recreate_tournaments_with_balanced_country_distribution():
    """Recreate tournaments with better balanced country distribution"""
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
        
        print("Recreating tournaments with balanced country distribution:")
        print("=" * 60)
        
        total_tournaments_recreated = 0
        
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
            
            # Delete existing tournament and matches for this sport
            print(f"  Clearing existing tournament and matches...")
            clear_sport_tournament(sport.id)
            
            # Create new tournament with balanced country distribution
            print(f"  Creating new tournament with balanced country distribution...")
            success = create_balanced_tournament(sport, teams, countries)
            
            if success:
                total_tournaments_recreated += 1
                print(f"  ✓ Successfully recreated tournament")
            else:
                print(f"  ✗ Failed to recreate tournament")
        
        print("\n" + "=" * 60)
        print(f"SUMMARY:")
        print(f"  Tournaments recreated: {total_tournaments_recreated}")

def clear_sport_tournament(sport_id):
    """Clear tournament and matches for a specific sport"""
    try:
        # Delete all matches for this sport's tournaments
        # First get the tournament IDs for this sport
        tournament_ids = [t.id for t in Tournament.query.filter_by(sport_id=sport_id).all()]
        
        if tournament_ids:
            # First, clear the tournament_teams association table
            from app.models import tournament_teams
            db.session.execute(tournament_teams.delete().where(
                tournament_teams.c.tournament_id.in_(tournament_ids)
            ))
            
            # Delete all matches associated with these tournaments
            Match.query.filter(Match.tournament_id.in_(tournament_ids)).delete(synchronize_session=False)
            
            # Delete the tournaments themselves
            Tournament.query.filter(Tournament.sport_id == sport_id).delete(synchronize_session=False)
        
        db.session.commit()
        return True
    except Exception as e:
        db.session.rollback()
        print(f"    Error clearing tournament: {e}")
        return False

def create_balanced_tournament(sport, all_teams, countries):
    """Create a tournament with balanced country distribution in groups"""
    try:
        # Create the tournament with required date fields
        tournament = Tournament(
            name=f"{sport.name} Tournament",
            description=f"Tournament for {sport.name} with balanced country distribution",
            sport_id=sport.id,
            start_date=datetime.now(),
            end_date=datetime.now() + timedelta(days=30),
            status='ongoing',
            created_by_id=1  # Default admin ID
        )
        db.session.add(tournament)
        db.session.flush()
        
        # Add all teams to tournament
        for team in all_teams:
            tournament.teams.append(team)
        
        # Group teams by country
        teams_by_country = defaultdict(list)
        for team in all_teams:
            if team.country in countries:
                teams_by_country[team.country].append(team)
            else:
                # If team has no country, assign to a random country
                import random
                random_country = random.choice(countries)
                teams_by_country[random_country].append(team)
        
        # Distribute teams to groups with balanced country representation
        groups = distribute_teams_balanced(all_teams, teams_by_country, sport)
        
        # Generate matches for the groups
        generate_group_matches(groups, tournament.id)
        
        db.session.commit()
        return True
        
    except Exception as e:
        db.session.rollback()
        print(f"    Error creating tournament: {e}")
        return False

def distribute_teams_balanced(all_teams, teams_by_country, sport):
    """Distribute teams to groups with balanced country representation"""
    import random
    from app.services.group_stage_service import GroupStageService
    
    # Define the countries
    countries = ['Namibia', 'South Africa', 'Lesotho', 'Swaziland', 'Botswana']
    
    # Get sport code for group structure calculation
    sport_code = sport.code if hasattr(sport, 'code') else sport.name.lower()
    
    # Calculate group structure
    num_groups, group_sizes = GroupStageService.calculate_group_structure(len(all_teams), sport_code)
    print(f"    Group structure: {num_groups} groups with sizes {group_sizes}")
    
    # Create groups
    groups = {chr(65 + i): [] for i in range(num_groups)}  # A, B, C, etc.
    
    # For each country, distribute teams across groups as evenly as possible
    for country in countries:
        country_teams = list(teams_by_country[country])  # Create a copy
        random.shuffle(country_teams)  # Shuffle to randomize
        
        # Distribute country teams across groups in round-robin fashion
        for i, team in enumerate(country_teams):
            group_index = i % num_groups
            group_name = chr(65 + group_index)
            groups[group_name].append(team)
    
    # Ensure group sizes match the required structure
    # Flatten all teams and redistribute if needed to match exact group sizes
    all_assigned_teams = []
    for group_teams in groups.values():
        all_assigned_teams.extend(group_teams)
    
    # Redistribute to match exact group sizes while maintaining country balance
    final_groups = redistribute_to_match_group_sizes(groups, group_sizes, countries, teams_by_country)
    
    return final_groups

def redistribute_to_match_group_sizes(current_groups, target_group_sizes, countries, teams_by_country):
    """Redistribute teams to match exact group sizes while maintaining country balance"""
    import random
    
    # Create a copy of current groups
    groups = {name: list(teams) for name, teams in current_groups.items()}
    
    # Calculate current group sizes
    current_sizes = [len(groups[name]) for name in sorted(groups.keys())]
    target_sizes = list(target_group_sizes)
    
    # If sizes already match, return as is
    if current_sizes == target_sizes:
        return groups
    
    # Get all teams by country
    teams_by_country_and_group = defaultdict(lambda: defaultdict(list))
    for group_name, group_teams in groups.items():
        for team in group_teams:
            teams_by_country_and_group[team.country][group_name].append(team)
    
    # Adjust group sizes to match targets
    group_names = sorted(groups.keys())
    
    # First, make sure we don't exceed target sizes
    for i, (group_name, target_size) in enumerate(zip(group_names, target_sizes)):
        current_size = len(groups[group_name])
        if current_size > target_size:
            # Need to move teams out of this group
            excess_count = current_size - target_size
            # Move excess teams to other groups with space
            for _ in range(excess_count):
                if groups[group_name]:  # Make sure there are teams to move
                    team_to_move = groups[group_name].pop()
                    # Find a group with space
                    for j, (target_group_name, target_group_size) in enumerate(zip(group_names, target_sizes)):
                        if len(groups[target_group_name]) < target_group_size:
                            groups[target_group_name].append(team_to_move)
                            break
    
    # Then, fill groups that are under target size
    for i, (group_name, target_size) in enumerate(zip(group_names, target_sizes)):
        current_size = len(groups[group_name])
        if current_size < target_size:
            # Need to add teams to this group
            needed_count = target_size - current_size
            # Try to add teams while maintaining country balance
            for _ in range(needed_count):
                # Find a team from a group that has more than its fair share of that country
                team_added = False
                for country in countries:
                    # Count this country's teams in each group
                    country_counts = {}
                    for g_name in group_names:
                        country_counts[g_name] = len([t for t in groups[g_name] if t.country == country])
                    
                    # Find a group with more than average for this country
                    total_country_teams = sum(country_counts.values())
                    avg_country_teams = total_country_teams / len(group_names)
                    
                    # Find group with most of this country's teams
                    source_group = max(country_counts.keys(), key=lambda x: country_counts[x])
                    target_group = group_name
                    
                    # Only move if source has more than average and target needs teams
                    if (country_counts[source_group] > avg_country_teams and 
                        len(groups[target_group]) < target_sizes[group_names.index(target_group)] and
                        len(groups[source_group]) > target_sizes[group_names.index(source_group)]):
                        # Find a team of this country in the source group
                        country_teams_in_source = [t for t in groups[source_group] if t.country == country]
                        if country_teams_in_source:
                            team_to_move = country_teams_in_source[0]
                            groups[source_group].remove(team_to_move)
                            groups[target_group].append(team_to_move)
                            team_added = True
                            break
                
                # If we couldn't find a team to move for country balance, just add any team
                if not team_added:
                    # Find any group with extra teams
                    for source_group in group_names:
                        source_index = group_names.index(source_group)
                        if (len(groups[source_group]) > target_sizes[source_index] and
                            len(groups[group_name]) < target_size):
                            if groups[source_group]:
                                team_to_move = groups[source_group].pop()
                                groups[group_name].append(team_to_move)
                                break
    
    # Display final distribution
    print("    Final group distribution:")
    for group_name, group_teams in groups.items():
        country_counts = defaultdict(int)
        for team in group_teams:
            country_counts[team.country] += 1
        print(f"      Group {group_name}: {len(group_teams)} teams {dict(country_counts)}")
    
    return groups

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

def verify_improved_distribution():
    """Verify that the new distribution is improved"""
    app = create_app()
    
    with app.app_context():
        countries = ['Namibia', 'South Africa', 'Lesotho', 'Swaziland', 'Botswana']
        sport_codes = [
            'soccer', 'netball', 'snooker', 'snooker_doubles', 'table_tennis_all',
            'darts', 'volleyball', 'soccer_40_plus', 'lawn_tennis_all', 'ring_board',
            'morabaraba', 'chess', 'owela'
        ]
        
        print("\nVerifying improved country distribution:")
        print("=" * 50)
        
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
            from collections import defaultdict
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
                
                # Calculate balance
                counts = list(country_counts.values())
                if counts:
                    max_count = max(counts)
                    min_count = min(counts)
                    diff = max_count - min_count
                    balance_status = "PERFECT" if diff == 0 else ("GOOD" if diff <= 1 else "POOR")
                else:
                    balance_status = "NO DATA"
                
                print(f"  {group_name}: {len(teams)} teams ({balance_status})")
                for country in countries:
                    count = country_counts.get(country, 0)
                    print(f"    {country}: {count} teams")

if __name__ == "__main__":
    print("Recreating tournaments with balanced country distribution...")
    recreate_tournaments_with_balanced_country_distribution()
    print("\nVerifying improved distribution...")
    verify_improved_distribution()
    print("\nDone!")