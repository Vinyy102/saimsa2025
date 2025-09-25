#!/usr/bin/env python3
"""
Test script to verify that soccer with 50 teams correctly uses the 4-group structure.
"""

import sys
import os

# Add the current directory to the path so we can import the service
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the group stage service directly
from app.services.group_stage_service import GroupStageService

def test_soccer_50_teams():
    """Test group structure calculation for soccer with 50 teams"""
    
    print("Testing group structure calculation for soccer with 50 teams...")
    print("=" * 60)
    
    # Test soccer with 50 teams
    total_teams = 50
    sport_code = 'soccer'
    
    try:
        num_groups, group_sizes = GroupStageService.calculate_group_structure(total_teams, sport_code)
        qualified_teams = num_groups * 2  # 2 teams qualify from each group
        
        print(f"\nSoccer with {total_teams} teams:")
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
            
        # Check if we have exactly 4 groups (for 40+ teams)
        if num_groups == 4:
            print(f"  ✓ Correct number of groups (4)")
        else:
            print(f"  ✗ ERROR: Expected 4 groups for 40+ teams, got {num_groups}")
            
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
    test_soccer_50_teams()
    print("\n" + "=" * 60)
    print("Testing completed.")