#!/usr/bin/env python3
"""
Test script to verify that soccer 40+ generates exactly four groups.
Note: The 8-team maximum constraint is relaxed to accommodate all teams.
"""

import sys
import os

# Add the current directory to the path so we can import the service
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.group_stage_service import GroupStageService

def test_soccer_40_plus():
    """Test that soccer with 40+ teams generates exactly 4 groups"""
    
    print("Testing soccer group structure for 40+ teams...")
    print("=" * 60)
    
    # Test cases for soccer with 40+ teams
    test_cases = [
        (40, "40 teams"),
        (41, "41 teams"),
        (42, "42 teams"),
        (48, "48 teams"),
        (50, "50 teams"),
        (56, "56 teams"),
        (60, "60 teams"),
        (64, "64 teams"),
    ]
    
    all_passed = True
    
    for teams, description in test_cases:
        try:
            num_groups, group_sizes = GroupStageService.calculate_group_structure(teams, 'soccer')
            qualified = num_groups * 2
            
            print(f"\n{description}:")
            print(f"  Total teams: {teams}")
            print(f"  Groups: {num_groups}")
            print(f"  Group sizes: {group_sizes}")
            print(f"  Qualified teams: {qualified}")
            print(f"  Max group size: {max(group_sizes)}")
            
            # Check requirements
            correct_groups = (num_groups == 4)
            total_teams_correct = (sum(group_sizes) == teams)
            
            if correct_groups and total_teams_correct:
                print(f"  ✓ PASS: Exactly 4 groups created with all teams accommodated")
            else:
                print(f"  ✗ FAIL:")
                if not correct_groups:
                    print(f"    - Expected 4 groups, got {num_groups}")
                if not total_teams_correct:
                    print(f"    - Group sizes don't sum to total teams ({sum(group_sizes)} != {teams})")
                all_passed = False
                
        except Exception as e:
            print(f"  ✗ ERROR: {e}")
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ ALL TESTS PASSED: Soccer 40+ correctly generates exactly 4 groups")
        print("  Note: The 8-team maximum constraint is relaxed to accommodate all teams")
    else:
        print("✗ SOME TESTS FAILED: Soccer 40+ does not correctly generate 4 groups")
    
    return all_passed

def test_soccer_under_40():
    """Test that soccer with under 40 teams continues to use the standard 8-group structure"""
    
    print("\n\nTesting soccer group structure for under 40 teams...")
    print("=" * 60)
    
    # Test cases for soccer with under 40 teams
    test_cases = [
        (8, "8 teams"),
        (14, "14 teams"),
        (15, "15 teams"),
        (21, "21 teams"),
        (28, "28 teams"),
        (32, "32 teams"),
        (35, "35 teams"),
        (39, "39 teams"),
    ]
    
    all_passed = True
    
    for teams, description in test_cases:
        try:
            num_groups, group_sizes = GroupStageService.calculate_group_structure(teams, 'soccer')
            qualified = num_groups * 2
            
            print(f"\n{description}:")
            print(f"  Total teams: {teams}")
            print(f"  Groups: {num_groups}")
            print(f"  Group sizes: {group_sizes}")
            print(f"  Qualified teams: {qualified}")
            
            # Check requirements (should be 8 groups with max 7 teams)
            correct_groups = (num_groups == 8)
            max_teams_limit = (max(group_sizes) <= 7)
            total_teams_correct = (sum(group_sizes) == teams)
            
            if correct_groups and max_teams_limit and total_teams_correct:
                print(f"  ✓ PASS: All requirements met")
            else:
                print(f"  ✗ FAIL:")
                if not correct_groups:
                    print(f"    - Expected 8 groups, got {num_groups}")
                if not max_teams_limit:
                    print(f"    - Group exceeds 7 teams (max: {max(group_sizes)})")
                if not total_teams_correct:
                    print(f"    - Group sizes don't sum to total teams ({sum(group_sizes)} != {teams})")
                all_passed = False
                
        except Exception as e:
            print(f"  ✗ ERROR: {e}")
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ ALL TESTS PASSED: Soccer under 40 correctly uses 8 groups with max 7 teams per group")
    else:
        print("✗ SOME TESTS FAILED: Soccer under 40 does not correctly use 8 groups with max 7 teams per group")
    
    return all_passed

if __name__ == "__main__":
    print("SOCCER 40+ GROUP STRUCTURE VERIFICATION")
    print("=" * 60)
    
    # Run both test suites
    result_40_plus = test_soccer_40_plus()
    result_under_40 = test_soccer_under_40()
    
    print("\n" + "=" * 60)
    print("FINAL RESULTS:")
    print(f"Soccer 40+: {'PASS' if result_40_plus else 'FAIL'}")
    print(f"Soccer under 40: {'PASS' if result_under_40 else 'FAIL'}")
    
    if result_40_plus and result_under_40:
        print("\n✓ ALL TESTS PASSED: Soccer group structure implementation is correct!")
        print("  - Soccer 40+: Generates exactly 4 groups (8-team maximum constraint relaxed)")
        print("  - Soccer under 40: Uses standard 8 groups with max 7 teams per group")
        sys.exit(0)
    else:
        print("\n✗ SOME TESTS FAILED: Soccer group structure implementation needs review!")
        sys.exit(1)