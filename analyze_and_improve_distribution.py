import os
import sys
from collections import defaultdict

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import db, Sport, Team, Tournament, Match

def improve_country_distribution_in_existing_groups():
    """Improve country distribution in existing tournament groups without recreating tournaments"""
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
        
        print("Improving country distribution in existing tournament groups:")
        print("=" * 60)
        
        total_groups_improved = 0
        
        for sport_code in sport_codes:
            # Get the sport
            sport = Sport.query.filter_by(code=sport_code).first()
            if not sport:
                print(f"ERROR: Sport with code '{sport_code}' not found!")
                continue
            
            # Get tournament for this sport
            tournament = Tournament.query.filter_by(sport_id=sport.id).first()
            if not tournament:
                print(f"{sport.name}: No tournament found, skipping...")
                continue
            
            # Get group matches for this tournament
            matches = Match.query.filter_by(tournament_id=tournament.id, stage='group').all()
            
            if not matches:
                print(f"{sport.name}: No group matches found, skipping...")
                continue
            
            # Group matches by group
            groups = defaultdict(list)
            for match in matches:
                group_name = match.group_name
                groups[group_name].append(match)
            
            print(f"\n{sport.name}: {len(groups)} groups")
            
            # For each group, analyze country distribution and suggest improvements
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
                
                # Display current distribution
                print(f"  {group_name}: {len(teams)} teams - {dict(country_counts)}")
                
                # Check if improvement is needed
                counts = list(country_counts.values())
                if counts and len(counts) > 1:
                    max_count = max(counts)
                    min_count = min(counts)
                    diff = max_count - min_count
                    
                    if diff > 1:
                        print(f"    -> Needs improvement (difference: {diff})")
        
        print("\n" + "=" * 60)
        print("Analysis complete. To improve distribution:")
        print("1. Teams would need to be redistributed between groups")
        print("2. This would require recreating the tournament fixtures")
        print("3. Consider using the recreate_tournaments_balanced_fixed.py script")

def analyze_current_distribution():
    """Analyze the current country distribution in all tournament groups"""
    app = create_app()
    
    with app.app_context():
        countries = ['Namibia', 'South Africa', 'Lesotho', 'Swaziland', 'Botswana']
        sport_codes = [
            'soccer', 'netball', 'snooker', 'snooker_doubles', 'table_tennis_all',
            'darts', 'volleyball', 'soccer_40_plus', 'lawn_tennis_all', 'ring_board',
            'morabaraba', 'chess', 'owela'
        ]
        
        print("Current country distribution analysis:")
        print("=" * 50)
        
        overall_stats = {
            'total_groups': 0,
            'perfect_groups': 0,
            'good_groups': 0,  # Max difference of 1
            'poor_groups': 0   # Max difference > 1
        }
        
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
                group_name = match.group_name
                groups[group_name].append(match)
            
            print(f"\n{sport.name}:")
            
            # For each group, count teams by country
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
                
                # Calculate balance
                counts = list(country_counts.values())
                if counts and len(counts) > 1:
                    max_count = max(counts)
                    min_count = min(counts)
                    diff = max_count - min_count
                    
                    if diff == 0:
                        balance_status = "PERFECT"
                        overall_stats['perfect_groups'] += 1
                    elif diff == 1:
                        balance_status = "GOOD"
                        overall_stats['good_groups'] += 1
                    else:
                        balance_status = "POOR"
                        overall_stats['poor_groups'] += 1
                elif len(counts) <= 1:
                    balance_status = "PERFECT"
                    overall_stats['perfect_groups'] += 1
                else:
                    balance_status = "NO DATA"
                    overall_stats['poor_groups'] += 1
                
                overall_stats['total_groups'] += 1
                print(f"  {group_name}: {len(teams)} teams ({balance_status}) - {dict(country_counts)}")
        
        # Display overall summary
        print("\n" + "=" * 50)
        print("OVERALL SUMMARY:")
        print("=" * 50)
        print(f"Total groups analyzed: {overall_stats['total_groups']}")
        if overall_stats['total_groups'] > 0:
            print(f"Perfect distribution: {overall_stats['perfect_groups']} ({overall_stats['perfect_groups']/overall_stats['total_groups']*100:.1f}%)")
            print(f"Good distribution: {overall_stats['good_groups']} ({overall_stats['good_groups']/overall_stats['total_groups']*100:.1f}%)")
            print(f"Poor distribution: {overall_stats['poor_groups']} ({overall_stats['poor_groups']/overall_stats['total_groups']*100:.1f}%)")
            
            # Calculate balance score
            perfect_score = overall_stats['perfect_groups'] * 1.0
            good_score = overall_stats['good_groups'] * 0.7
            poor_score = overall_stats['poor_groups'] * 0.3
            total_possible_score = overall_stats['total_groups'] * 1.0
            
            if total_possible_score > 0:
                balance_score = (perfect_score + good_score + poor_score) / total_possible_score * 100
                print(f"\nCountry distribution balance score: {balance_score:.1f}%")
        else:
            print("No groups found to analyze.")

if __name__ == "__main__":
    print("Analyzing current country distribution...")
    analyze_current_distribution()
    print("\nDone!")