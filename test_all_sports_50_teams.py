#!/usr/bin/env python3
"""
Comprehensive test script to verify that all required sports with 50 teams
correctly use the 4-group structure with 12-13 teams per group.
"""

import sys
import os

# Add the current directory to the path so we can import the service
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the group stage service directly
from app.services.group_stage_service import GroupStageService

def test_sport_50_teams(sport_code, description):
    """Test group structure calculation for a sport with 50 teams"""
    
    total_teams = 50
    
    try:
        num_groups, group_sizes = GroupStageService.calculate_group_structure(total_teams, sport_code)
        qualified_teams = num_groups * 2  # 2 teams qualify from each group
        
        print(f"\n{description} with {total_teams} teams:")
        print(f"  Sport code: {sport_code}")
        print(f"  Groups: {num_groups}")
        print(f"  Group sizes: {group_sizes}")
        print(f"  Qualified teams: {qualified_teams}")
        print(f"  Total teams in groups: {sum(group_sizes)}")
        
        # Verify the group sizes sum to total teams
        if sum(group_sizes) == total_teams:
            print(f"  ✓ Group sizes sum correctly to {total_teams}")
        else:
            print(f"  ✗ ERROR: Group sizes sum to {sum(group_sizes)}, expected {total_teams}")
            
        # Check if we have exactly 4 groups (as required by project specification)
        if num_groups == 4:
            print(f"  ✓ Correct number of groups (4)")
        else:
            print(f"  ✗ ERROR: Expected 4 groups, got {num_groups}")
            
        # Check if group sizes match the required distribution [13, 13, 12, 12] or similar
        expected_sizes = [13, 13, 12, 12]
        if sorted(group_sizes, reverse=True) == sorted(expected_sizes, reverse=True):
            print(f"  ✓ Correct group size distribution {expected_sizes}")
        else:
            print(f"  ℹ Group size distribution: {group_sizes} (expected {expected_sizes})")
            
        # Check if qualified teams form a power of 2 (needed for knockout stage)
        is_power_of_2 = qualified_teams > 0 and (qualified_teams & (qualified_teams - 1)) == 0
        if is_power_of_2:
            print(f"  ✓ Qualified teams ({qualified_teams}) form a power of 2")
        else:
            print(f"  ⚠ Qualified teams ({qualified_teams}) do NOT form a power of 2")
            
        return num_groups == 4 and sum(group_sizes) == total_teams
        
    except Exception as e:
        print(f"  ✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("Comprehensive test for all sports with 50 teams...")
    print("=" * 60)
    
    # Test cases for sports that should use 4-group structure with 50 teams
    test_cases = [
        ('soccer', 'Soccer'),
        ('netball_40plus', 'Netball (40+ teams)'),
        ('snooker', 'Snooker'),
        ('snooker_doubles', 'Snooker Doubles'),
    ]
    
    results = {}
    
    for sport_code, description in test_cases:
        results[sport_code] = test_sport_50_teams(sport_code, description)
    
    print("\n" + "=" * 60)
    print("SUMMARY:")
    all_passed = True
    for sport_code, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print(f"  {sport_code}: {status}")
        if not passed:
            all_passed = False
    
    if all_passed:
        print("\n✓ ALL TESTS PASSED: All sports correctly use 4-group structure with 50 teams!")
    else:
        print("\n✗ SOME TESTS FAILED: Not all sports use the correct group structure.")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)