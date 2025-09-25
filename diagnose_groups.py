import sys
import os

# Add the current directory to the path
sys.path.append(os.path.dirname(__file__))

# Import the group stage service
from app.services.group_stage_service import GroupStageService

def diagnose_group_distribution():
    """Diagnose issues with group distribution"""
    print("Diagnosing group distribution issues...")
    print("=" * 50)
    
    # Test specific cases that should work
    test_cases = [
        (28, 'soccer', 'Should be 4 teams per group'),
        (28, 'netball', 'Should be 4 teams per group'),
        (28, 'snooker', 'Should be 4 teams per group'),
        (28, 'snooker_doubles', 'Should be 4 teams per group'),
        (56, 'soccer', 'Should be 7 teams per group (max)'),
        (14, 'soccer', 'Should be [2,2,2,2,2,2,1,1]'),
    ]
    
    for teams, sport, expected in test_cases:
        try:
            num_groups, group_sizes = GroupStageService.calculate_group_structure(teams, sport)
            total = sum(group_sizes)
            max_size = max(group_sizes) if group_sizes else 0
            qualified = num_groups * 2
            
            print(f"\n{sport.upper()} with {teams} teams:")
            print(f"  Expected: {expected}")
            print(f"  Actual: {num_groups} groups with sizes {group_sizes}")
            print(f"  Total teams: {total} (should be {teams})")
            print(f"  Max group size: {max_size} (should be ≤ 7)")
            print(f"  Qualified teams: {qualified}")
            
            # Check if it meets requirements
            correct_groups = (num_groups == 8)
            correct_total = (total == teams)
            correct_max = (max_size <= 7)
            
            if correct_groups and correct_total and correct_max:
                print(f"  Status: ✓ PASS")
            else:
                print(f"  Status: ✗ FAIL")
                if not correct_groups:
                    print(f"    - Wrong number of groups: {num_groups} (should be 8)")
                if not correct_total:
                    print(f"    - Wrong total teams: {total} (should be {teams})")
                if not correct_max:
                    print(f"    - Group too large: {max_size} (should be ≤ 7)")
                    
        except Exception as e:
            print(f"\n{sport.upper()} with {teams} teams:")
            print(f"  Expected: {expected}")
            print(f"  ERROR: {e}")
            print(f"  Status: ✗ FAIL - Exception occurred")

def check_method_routing():
    """Check which method is being called for specific sports"""
    print("\n\nChecking method routing...")
    print("=" * 30)
    
    # Check what method is called for soccer
    try:
        # Monkey patch to see which method is called
        original_soccer = GroupStageService._calculate_groups_for_soccer
        original_specific = GroupStageService._calculate_groups_for_specific_sports
        
        def traced_soccer(total_teams):
            print(f"  _calculate_groups_for_soccer called with {total_teams} teams")
            return original_soccer(total_teams)
            
        def traced_specific(total_teams):
            print(f"  _calculate_groups_for_specific_sports called with {total_teams} teams")
            return original_specific(total_teams)
            
        GroupStageService._calculate_groups_for_soccer = traced_soccer
        GroupStageService._calculate_groups_for_specific_sports = traced_specific
        
        print("Testing soccer:")
        GroupStageService.calculate_group_structure(14, 'soccer')
        
        print("\nTesting netball:")
        GroupStageService.calculate_group_structure(14, 'netball')
        
        # Restore original methods
        GroupStageService._calculate_groups_for_soccer = original_soccer
        GroupStageService._calculate_groups_for_specific_sports = original_specific
        
    except Exception as e:
        print(f"Error in method routing check: {e}")

if __name__ == "__main__":
    diagnose_group_distribution()
    check_method_routing()