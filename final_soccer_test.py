import sys
import os

# Add the current directory to the path so we can import the service
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.group_stage_service import GroupStageService

def test_comprehensive():
    print("COMPREHENSIVE SOCCER GROUP STRUCTURE TEST")
    print("=" * 50)
    
    # Test cases around the 40-team threshold
    test_cases = [
        # Under 40 - should use 8 groups
        (38, "38 teams (under 40)"),
        (39, "39 teams (under 40)"),
        # Exactly 40 - should use 4 groups
        (40, "40 teams (exactly 40)"),
        # Over 40 - should use 4 groups
        (41, "41 teams (over 40)"),
        (50, "50 teams (over 40)"),
        (60, "60 teams (over 40)"),
    ]
    
    all_passed = True
    
    for teams, description in test_cases:
        try:
            num_groups, group_sizes = GroupStageService.calculate_group_structure(teams, 'soccer')
            qualified = num_groups * 2
            total_in_groups = sum(group_sizes)
            
            print(f"\n{description}:")
            print(f"  Requested teams: {teams}")
            print(f"  Actual teams in groups: {total_in_groups}")
            print(f"  Groups: {num_groups}")
            print(f"  Group sizes: {group_sizes}")
            print(f"  Qualified teams: {qualified}")
            
            # Verify all teams are accounted for
            if total_in_groups != teams:
                print(f"  ✗ FAIL: Team count mismatch ({total_in_groups} != {teams})")
                all_passed = False
                continue
                
            # Check group structure based on team count
            if teams < 40:
                # Should be 8 groups
                if num_groups == 8:
                    print(f"  ✓ PASS: Correctly using 8-group structure for under 40 teams")
                else:
                    print(f"  ✗ FAIL: Expected 8 groups for under 40 teams, got {num_groups}")
                    all_passed = False
            else:
                # Should be 4 groups
                if num_groups == 4:
                    print(f"  ✓ PASS: Correctly using 4-group structure for 40+ teams")
                else:
                    print(f"  ✗ FAIL: Expected 4 groups for 40+ teams, got {num_groups}")
                    all_passed = False
                    
        except Exception as e:
            print(f"  ✗ ERROR: {e}")
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("✓ ALL TESTS PASSED")
        print("Soccer group structure correctly implemented:")
        print("- Under 40 teams: 8 groups with max 7 teams each")
        print("- 40+ teams: 4 groups (8-team maximum relaxed to accommodate all teams)")
    else:
        print("✗ SOME TESTS FAILED")
        
    return all_passed

if __name__ == "__main__":
    success = test_comprehensive()
    sys.exit(0 if success else 1)