#!/usr/bin/env python3
"""
Test script to verify that netball 40+ generates exactly four groups.
"""

import sys
import os

# Add the current directory to the path so we can import the service
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.group_stage_service import GroupStageService

def test_netball_40_plus():
    """Test that netball with 40+ teams generates exactly 4 groups"""
    
    print("Testing netball group structure for 40+ teams...")
    print("=" * 60)
    
    # Test cases for netball with 40+ teams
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
            num_groups, group_sizes = GroupStageService.calculate_group_structure(teams, 'netball')
            qualified = num_groups * 2
            
            print(f"\n{description}:")
            print(f"  Total teams: {teams}")
            print(f"  Groups: {num_groups}")
            print(f"  Group sizes: {group_sizes}")
            print(f"  Qualified teams: {qualified}")
            
            # Verify the group sizes sum to total teams
            if sum(group_sizes) == teams:
                print(f"  ✓ Group sizes sum correctly to {teams}")
            else:
                print(f"  ✗ ERROR: Group sizes sum to {sum(group_sizes)}, expected {teams}")
                all_passed = False
                
            # Check if we have exactly 4 groups for 40+ teams
            if num_groups == 4:
                print(f"  ✓ Correctly using 4-group structure for 40+ teams")
            else:
                print(f"  ✗ ERROR: Expected 4 groups for 40+ teams, got {num_groups}")
                all_passed = False
                
        except Exception as e:
            print(f"\n{description}:")
            print(f"  ✗ ERROR: {e}")
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ ALL TESTS PASSED")
        print("Netball group structure correctly implemented:")
        print("- Under 40 teams: 8 groups with max 7 teams each")
        print("- 40+ teams: 4 groups (8-team maximum relaxed to accommodate all teams)")
    else:
        print("✗ SOME TESTS FAILED")
        
    return all_passed

if __name__ == "__main__":
    success = test_netball_40_plus()
    sys.exit(0 if success else 1)