#!/usr/bin/env python3
"""
Test script to verify that snooker and snooker doubles with 50 teams
correctly use the 4-group structure with 12-13 teams per group.
"""

import sys
import os

# Add the current directory to the path so we can import the service
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the group stage service directly
from app.services.group_stage_service import GroupStageService

def test_snooker_50_teams():
    """Test group structure calculation for snooker with 50 teams"""
    
    print("Testing group structure calculation for snooker with 50 teams...")
    print("=" * 60)
    
    # Test snooker with 50 teams
    total_teams = 50
    sport_code = 'snooker'
    
    try:
        num_groups, group_sizes = GroupStageService.calculate_group_structure(total_teams, sport_code)
        qualified_teams = num_groups * 2  # 2 teams qualify from each group
        
        print(f"\nSnooker with {total_teams} teams:")
        print(f"  Sport: {sport_code}")
        print(f"  Groups: {num_groups}")
        print(f"  Group sizes: {group_sizes}")
        print(f"  Qualified teams: {qualified_teams}")
        print(f"  Total teams in groups: {sum(group_sizes)}")
        
        # Verify the group sizes sum to total teams
        if sum(group_sizes) == total_teams:
            print(f"  ✓ Group sizes sum correctly to {total_teams}")
        else:
            print(f"  ✗ ERROR: Group sizes sum to {sum(group_sizes)}, expected {total_teams}")
            
        # Check if we have exactly 4 groups
        if num_groups == 4:
            print(f"  ✓ Correct number of groups (4)")
        else:
            print(f"  ✗ ERROR: Expected 4 groups, got {num_groups}")
            
        # Check if group sizes match the required distribution [13, 13, 12, 12]
        expected_sizes = [13, 13, 12, 12]
        if sorted(group_sizes, reverse=True) == sorted(expected_sizes, reverse=True):
            print(f"  ✓ Correct group size distribution {expected_sizes}")
        else:
            print(f"  ✗ ERROR: Expected group sizes {expected_sizes}, got {group_sizes}")
            
        # Check if qualified teams form a power of 2 (needed for knockout stage)
        is_power_of_2 = qualified_teams > 0 and (qualified_teams & (qualified_teams - 1)) == 0
        if is_power_of_2:
            print(f"  ✓ Qualified teams ({qualified_teams}) form a power of 2")
        else:
            print(f"  ⚠ Qualified teams ({qualified_teams}) do NOT form a power of 2")
            
    except Exception as e:
        print(f"  ✗ ERROR: {e}")
        import traceback
        traceback.print_exc()

def test_snooker_doubles_50_teams():
    """Test group structure calculation for snooker doubles with 50 teams"""
    
    print("\n\nTesting group structure calculation for snooker doubles with 50 teams...")
    print("=" * 60)
    
    # Test snooker doubles with 50 teams
    total_teams = 50
    sport_code = 'snooker_doubles'
    
    try:
        num_groups, group_sizes = GroupStageService.calculate_group_structure(total_teams, sport_code)
        qualified_teams = num_groups * 2  # 2 teams qualify from each group
        
        print(f"\nSnooker doubles with {total_teams} teams:")
        print(f"  Sport: {sport_code}")
        print(f"  Groups: {num_groups}")
        print(f"  Group sizes: {group_sizes}")
        print(f"  Qualified teams: {qualified_teams}")
        print(f"  Total teams in groups: {sum(group_sizes)}")
        
        # Verify the group sizes sum to total teams
        if sum(group_sizes) == total_teams:
            print(f"  ✓ Group sizes sum correctly to {total_teams}")
        else:
            print(f"  ✗ ERROR: Group sizes sum to {sum(group_sizes)}, expected {total_teams}")
            
        # Check if we have exactly 4 groups
        if num_groups == 4:
            print(f"  ✓ Correct number of groups (4)")
        else:
            print(f"  ✗ ERROR: Expected 4 groups, got {num_groups}")
            
        # Check if group sizes match the required distribution [13, 13, 12, 12]
        expected_sizes = [13, 13, 12, 12]
        if sorted(group_sizes, reverse=True) == sorted(expected_sizes, reverse=True):
            print(f"  ✓ Correct group size distribution {expected_sizes}")
        else:
            print(f"  ✗ ERROR: Expected group sizes {expected_sizes}, got {group_sizes}")
            
        # Check if qualified teams form a power of 2 (needed for knockout stage)
        is_power_of_2 = qualified_teams > 0 and (qualified_teams & (qualified_teams - 1)) == 0
        if is_power_of_2:
            print(f"  ✓ Qualified teams ({qualified_teams}) form a power of 2")
        else:
            print(f"  ⚠ Qualified teams ({qualified_teams}) do NOT form a power of 2")
            
    except Exception as e:
        print(f"  ✗ ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_snooker_50_teams()
    test_snooker_doubles_50_teams()
    print("\n" + "=" * 60)
    print("Testing completed.")