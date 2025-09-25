#!/usr/bin/env python3
"""
Diagnose group distribution issues
"""

import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Sport, Team
from app.services.group_stage_service import GroupStageService

def diagnose_group_distribution():
    """Diagnose group distribution with different team counts"""
    app = create_app()
    
    with app.app_context():
        print("=== DIAGNOSING GROUP DISTRIBUTION ===")
        
        # Get Soccer sport
        sport = Sport.query.filter_by(name="Soccer").first()
        if not sport:
            print("❌ Soccer sport not found")
            return
            
        # Test group structure calculation with different team counts
        team_counts = [4, 6, 8, 12, 16, 20, 24, 32]
        
        for team_count in team_counts:
            print(f"\n--- {team_count} teams ---")
            try:
                num_groups, group_sizes = GroupStageService.calculate_group_structure(
                    team_count,
                    sport.code if hasattr(sport, 'code') else sport.name.lower()
                )
                print(f"  Groups: {num_groups}")
                print(f"  Group sizes: {group_sizes}")
                
                # Calculate total teams and matches per group
                total_teams = sum(group_sizes)
                matches_per_group = [size * (size - 1) // 2 for size in group_sizes]
                total_matches = sum(matches_per_group)
                
                print(f"  Total teams: {total_teams}")
                print(f"  Matches per group: {matches_per_group}")
                print(f"  Total matches: {total_matches}")
                
            except Exception as e:
                print(f"  ERROR: {e}")

def test_group_generation_with_specific_counts():
    """Test group generation with specific team counts"""
    app = create_app()
    
    with app.app_context():
        print("\n=== TESTING GROUP GENERATION WITH SPECIFIC COUNTS ===")
        
        # Get Soccer sport
        sport = Sport.query.filter_by(name="Soccer").first()
        if not sport:
            print("❌ Soccer sport not found")
            return
            
        # Get all teams
        teams = Team.query.filter_by(sport_id=sport.id).all()
        print(f"Total available teams: {len(teams)}")
        
        # Test with different counts
        test_counts = [6, 8, 12, 16]
        
        for count in test_counts:
            if len(teams) < count:
                print(f"\n⚠️  Only {len(teams)} teams available, skipping {count} team test")
                continue
                
            print(f"\n--- Testing group generation with {count} teams ---")
            team_ids = [team.id for team in teams[:count]]
            
            try:
                result = GroupStageService.generate_group_stage(
                    team_ids=team_ids,
                    sport_code=sport.code if hasattr(sport, 'code') else sport.name.lower()
                )
                
                print(f"  Fixtures created: {result['fixtures_created']}")
                print(f"  Number of groups: {result['num_groups']}")
                print(f"  Group sizes: {result['group_sizes']}")
                
                # Show group assignments
                if 'groups' in result:
                    print("  Group assignments:")
                    for group_name, group_teams in result['groups'].items():
                        print(f"    Group {group_name}: {len(group_teams)} teams")
                        
            except Exception as e:
                print(f"  ERROR: {e}")
                import traceback
                traceback.print_exc()

if __name__ == "__main__":
    diagnose_group_distribution()
    test_group_generation_with_specific_counts()