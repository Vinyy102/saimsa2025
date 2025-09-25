import os
import sys
from collections import defaultdict

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import db, Sport, Team, Tournament, Match

def analyze_country_distribution_in_existing_groups():
    """Analyze country distribution in existing tournament groups"""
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
        
        print("Analyzing country distribution in existing tournament groups:")
        print("=" * 70)
        
        overall_stats = {
            'total_groups': 0,
            'perfectly_balanced_groups': 0,
            'well_balanced_groups': 0,  # Groups where max-min country count <= 1
            'poorly_balanced_groups': 0
        }
        
        for sport_code in sport_codes:
            sport = Sport.query.filter_by(code=sport_code).first()
            if not sport:
                print(f"ERROR: Sport with code '{sport_code}' not found!")
                continue
            
            # Get tournament for this sport
            tournament = Tournament.query.filter_by(sport_id=sport.id).first()
            if not tournament:
                print(f"{sport.name}: No tournament found")
                continue
            
            # Get group matches for this tournament
            matches = Match.query.filter_by(tournament_id=tournament.id, stage='group').all()
            
            if not matches:
                print(f"{sport.name}: No group matches found")
                continue
            
            # Group matches by group
            groups = defaultdict(list)
            for match in matches:
                # Extract group name from group_name field (e.g., "Group A")
                group_name = match.group_name if match.group_name else "Unknown"
                groups[group_name].append(match)
            
            print(f"\n{sport.name}:")
            
            # For each group, count teams by country
            sport_total_groups = 0
            sport_perfect_groups = 0
            sport_well_balanced_groups = 0
            sport_poorly_balanced_groups = 0
            
            for group_name, group_matches in groups.items():
                # Get unique teams in this group
                team_ids = set()
                for match in group_matches:
                    if match.home_team_id:
                        team_ids.add(match.home_team_id)
                    if match.away_team_id:
                        team_ids.add(match.away_team_id)
                
                # Get team details
                teams = Team.query.filter(Team.id.in_(list(team_ids))).all()
                
                # Count by country
                country_counts = defaultdict(int)
                for team in teams:
                    if team.country in countries:
                        country_counts[team.country] += 1
                
                # Calculate balance metrics
                counts = list(country_counts.values())
                if counts:
                    max_count = max(counts)
                    min_count = min(counts)
                    diff = max_count - min_count
                    
                    if diff == 0:
                        balance_status = "PERFECT"
                        sport_perfect_groups += 1
                        overall_stats['perfectly_balanced_groups'] += 1
                    elif diff <= 1:
                        balance_status = "GOOD"
                        sport_well_balanced_groups += 1
                        overall_stats['well_balanced_groups'] += 1
                    else:
                        balance_status = "POOR"
                        sport_poorly_balanced_groups += 1
                        overall_stats['poorly_balanced_groups'] += 1
                else:
                    balance_status = "NO DATA"
                    sport_poorly_balanced_groups += 1
                    overall_stats['poorly_balanced_groups'] += 1
                
                # Display group information
                print(f"  {group_name}: {len(teams)} teams ({balance_status})")
                for country in countries:
                    count = country_counts.get(country, 0)
                    print(f"    {country}: {count} teams")
                
                sport_total_groups += 1
                overall_stats['total_groups'] += 1
            
            # Display sport summary
            print(f"  Sport summary: {sport_total_groups} groups, "
                  f"{sport_perfect_groups} perfect, "
                  f"{sport_well_balanced_groups} good, "
                  f"{sport_poorly_balanced_groups} poor")
        
        # Display overall summary
        print("\n" + "=" * 70)
        print("OVERALL SUMMARY:")
        print("=" * 70)
        print(f"Total groups analyzed: {overall_stats['total_groups']}")
        print(f"Perfectly balanced groups: {overall_stats['perfectly_balanced_groups']} "
              f"({overall_stats['perfectly_balanced_groups']/overall_stats['total_groups']*100:.1f}%)")
        print(f"Well balanced groups: {overall_stats['well_balanced_groups']} "
              f"({overall_stats['well_balanced_groups']/overall_stats['total_groups']*100:.1f}%)")
        print(f"Poorly balanced groups: {overall_stats['poorly_balanced_groups']} "
              f"({overall_stats['poorly_balanced_groups']/overall_stats['total_groups']*100:.1f}%)")
        
        # Calculate overall balance score
        perfect_score = overall_stats['perfectly_balanced_groups'] * 1.0
        good_score = overall_stats['well_balanced_groups'] * 0.7
        poor_score = overall_stats['poorly_balanced_groups'] * 0.3
        total_possible_score = overall_stats['total_groups'] * 1.0
        
        if total_possible_score > 0:
            balance_score = (perfect_score + good_score + poor_score) / total_possible_score * 100
            print(f"\nOverall country distribution balance score: {balance_score:.1f}%")

def suggest_improvements():
    """Suggest improvements for better country distribution"""
    app = create_app()
    
    with app.app_context():
        countries = ['Namibia', 'South Africa', 'Lesotho', 'Swaziland', 'Botswana']
        sport_codes = [
            'soccer', 'netball', 'snooker', 'snooker_doubles', 'table_tennis_all',
            'darts', 'volleyball', 'soccer_40_plus', 'lawn_tennis_all', 'ring_board',
            'morabaraba', 'chess', 'owela'
        ]
        
        print("\n\nSuggestions for improving country distribution:")
        print("=" * 50)
        
        improvements_needed = False
        
        for sport_code in sport_codes:
            sport = Sport.query.filter_by(code=sport_code).first()
            if not sport:
                continue
            
            # Get tournament for this sport
            tournament = Tournament.query.filter_by(sport_id=sport.id).first()
            if not tournament:
                continue
            
            # Get group matches for this tournament
            matches = Match.query.filter_by(tournament_id=tournament.id, stage='group').all()
            
            if not matches:
                continue
            
            # Group matches by group
            groups = defaultdict(list)
            for match in matches:
                group_name = match.group_name if match.group_name else "Unknown"
                groups[group_name].append(match)
            
            # Check each group for balance issues
            for group_name, group_matches in groups.items():
                # Get unique teams in this group
                team_ids = set()
                for match in group_matches:
                    if match.home_team_id:
                        team_ids.add(match.home_team_id)
                    if match.away_team_id:
                        team_ids.add(match.away_team_id)
                
                # Get team details
                teams = Team.query.filter(Team.id.in_(list(team_ids))).all()
                
                # Count by country
                country_counts = defaultdict(int)
                for team in teams:
                    if team.country in countries:
                        country_counts[team.country] += 1
                
                # Calculate if this group needs improvement
                counts = list(country_counts.values())
                if counts and len(counts) > 1:
                    max_count = max(counts)
                    min_count = min(counts)
                    diff = max_count - min_count
                    
                    # Suggest improvement if difference is more than 1
                    if diff > 1:
                        improvements_needed = True
                        print(f"\n{sport.name} - {group_name}:")
                        print(f"  Current distribution: {dict(country_counts)}")
                        print(f"  Issue: Max difference is {diff} teams")
                        print(f"  Suggestion: Redistribute teams to reduce the difference to 1 or 0")
        
        if not improvements_needed:
            print("No major improvements needed. Country distribution is generally well balanced.")
        else:
            print("\nTo implement these improvements:")
            print("1. Clear existing tournament fixtures")
            print("2. Recreate tournaments using balanced assignment algorithms")
            print("3. Consider using the ensure_country_distribution_in_groups.py script")

if __name__ == "__main__":
    print("Analyzing country distribution in existing tournament groups...")
    analyze_country_distribution_in_existing_groups()
    suggest_improvements()
    print("\nDone!")