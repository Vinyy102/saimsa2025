#!/usr/bin/env python3
"""
Test script to verify that soccer, snooker, and snooker doubles always create exactly 8 groups
"""

import sys
import os

# Add the current directory to the path so we can import the service
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# Import the group stage service directly
from app.services.group_stage_service import GroupStageService

def test_eight_groups_fix():
    """Test that soccer, snooker, and snooker doubles always create exactly 8 groups"""
    
    # Test cases for specific sports
    test_cases = [
        # (total_teams, sport_code, description)
        (8, 'soccer', 'Soccer with 8 teams'),
        (14, 'soccer', 'Soccer with 14 teams'),
        (21, 'soccer', 'Soccer with 21 teams'),
        (28, 'soccer', 'Soccer with 28 teams'),
        (35, 'soccer', 'Soccer with 35 teams'),
        (42, 'soccer', 'Soccer with 42 teams'),
        (49, 'soccer', 'Soccer with 49 teams'),
        (56, 'soccer', 'Soccer with 56 teams'),
        (8, 'snooker', 'Snooker with 8 teams'),
        (14, 'snooker', 'Snooker with 14 teams'),
        (21, 'snooker', 'Snooker with 21 teams'),
        (28, 'snooker', 'Snooker with 28 teams'),
        (35, 'snooker', 'Snooker with 35 teams'),
        (42, 'snooker', 'Snooker with 42 teams'),
        (49, 'snooker', 'Snooker with 49 teams'),
        (50, 'snooker', 'Snooker with 50 teams (should now use 8 groups)'),
        (56, 'snooker', 'Snooker with 56 teams'),
        (8, 'snooker_doubles', 'Snooker doubles with 8 teams'),
        (14, 'snooker_doubles', 'Snooker doubles with 14 teams'),
        (21, 'snooker_doubles', 'Snooker doubles with 21 teams'),
        (28, 'snooker_doubles', 'Snooker doubles with 28 teams'),
        (35, 'snooker_doubles', 'Snooker doubles with 35 teams'),
        (42, 'snooker_doubles', 'Snooker doubles with 42 teams'),
        (49, 'snooker_doubles', 'Snooker doubles with 49 teams'),
        (50, 'snooker_doubles', 'Snooker doubles with 50 teams (should now use 8 groups)'),
        (56, 'snooker_doubles', 'Snooker doubles with 56 teams'),
    ]
    
    print("Testing that soccer, snooker, and snooker doubles always create exactly 8 groups:")
    print("=" * 80)
    
    all_passed = True
    
    for total_teams, sport_code, description in test_cases:
        try:
            num_groups, group_sizes = GroupStageService.calculate_group_structure(total_teams, sport_code)
            qualified_teams = num_groups * 2  # 2 teams qualify from each group
            total_in_groups = sum(group_sizes)
            max_group_size = max(group_sizes) if group_sizes else 0
            
            print(f"\n{description}")
            print(f"  Total teams: {total_teams}")
            print(f"  Sport: {sport_code}")
            print(f"  Groups: {num_groups}")
            print(f"  Group sizes: {group_sizes}")
            print(f"  Total in groups: {total_in_groups}")
            print(f"  Max group size: {max_group_size}")
            print(f"  Qualified teams: {qualified_teams}")
            
            # Verify the requirements
            correct_groups = (num_groups == 8)
            correct_distribution = (total_in_groups == total_teams)
            correct_max_size = (max_group_size <= 7)
            
            if correct_groups and correct_distribution and correct_max_size:
                print(f"  ✓ PASS: All requirements met")
            else:
                print(f"  ✗ FAIL:")
                if not correct_groups:
                    print(f"    - Expected 8 groups, got {num_groups}")
                if not correct_distribution:
                    print(f"    - Expected total {total_teams} teams, got {total_in_groups}")
                if not correct_max_size:
                    print(f"    - Expected max group size 7, got {max_group_size}")
                all_passed = False
                
        except Exception as e:
            print(f"\n{description}")
            print(f"  ✗ ERROR: {e}")
            all_passed = False
    
    print("\n" + "=" * 80)
    if all_passed:
        print("✓ ALL TESTS PASSED: Soccer, snooker, and snooker doubles always create exactly 8 groups!")
    else:
        print("✗ SOME TESTS FAILED: Not all sports are creating exactly 8 groups.")
    
    return all_passed

if __name__ == "__main__":
    success = test_eight_groups_fix()
    sys.exit(0 if success else 1)