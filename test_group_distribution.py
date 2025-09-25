#!/usr/bin/env python3

import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

def test_group_distribution():
    """Test group distribution for different team counts"""
    
    # Import after setting up path
    from app.services.group_stage_service import GroupStageService
    
    # Test different team counts for specific sports
    team_counts = [8, 9, 10, 14, 15, 16, 21, 28, 35, 42, 49, 56]
    sports = ['netball', 'snooker', 'snooker_doubles']
    
    print("Testing group distribution for specific sports:")
    print("=" * 60)
    
    for sport in sports:
        print(f"\n{sport.upper()}:")
        for teams in team_counts:
            try:
                num_groups, group_sizes = GroupStageService.calculate_group_structure(teams, sport)
                total_in_groups = sum(group_sizes)
                max_size = max(group_sizes) if group_sizes else 0
                qualified = num_groups * 2
                
                print(f"  Teams: {teams:2d} | Groups: {num_groups:2d} | Sizes: {group_sizes} | Max: {max_size} | Qualified: {qualified:2d}")
            except Exception as e:
                print(f"  Teams: {teams:2d} | ERROR: {e}")

if __name__ == "__main__":
    test_group_distribution()