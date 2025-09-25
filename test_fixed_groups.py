import sys
import os

# Add the current directory to the path
sys.path.append(os.path.dirname(__file__))

# Import the group stage service
from app.services.group_stage_service import GroupStageService

def test_fixed_groups():
    """Test that the application uses exactly 8 groups for specific sports"""
    sports = ['soccer', 'netball', 'snooker', 'snooker_doubles']
    
    # Test with different team counts
    team_counts = [8, 14, 16, 21, 28, 35, 42, 49, 56, 63, 70]
    
    print("Testing that specific sports always use exactly 8 groups:")
    print("=" * 60)
    
    for sport in sports:
        print(f"\n{sport.upper()}:")
        all_correct = True
        for teams in team_counts:
            try:
                num_groups, group_sizes = GroupStageService.calculate_group_structure(teams, sport)
                total_in_groups = sum(group_sizes)
                max_group_size = max(group_sizes) if group_sizes else 0
                qualified = num_groups * 2
                
                # Check if it meets our requirements
                correct_groups = (num_groups == 8)
                correct_distribution = (total_in_groups == teams)
                correct_max_size = (max_group_size <= 7)
                
                status = "✓" if (correct_groups and correct_distribution and correct_max_size) else "✗"
                
                print(f"  {status} Teams: {teams:2d} | Groups: {num_groups} | Max size: {max_group_size} | Sizes: {group_sizes}")
                
                if not (correct_groups and correct_distribution and correct_max_size):
                    all_correct = False
                    
            except Exception as e:
                print(f"  ✗ Teams: {teams:2d} | ERROR: {e}")
                all_correct = False
        
        overall_status = "✓ PASS" if all_correct else "✗ FAIL"
        print(f"  Overall: {overall_status}")

def test_error_case():
    """Test that the application raises an error when teams > 56 (8 groups * 7 max teams)"""
    print("\n\nTesting error case for too many teams:")
    print("=" * 40)
    
    sports = ['soccer', 'netball', 'snooker', 'snooker_doubles']
    
    # Test with more than 56 teams (8 groups * 7 max teams per group)
    try:
        for sport in sports:
            num_groups, group_sizes = GroupStageService.calculate_group_structure(57, sport)
            print(f"  ✗ {sport}: Should have raised an error but didn't")
    except ValueError as e:
        print(f"  ✓ Correctly raised error: {e}")
    except Exception as e:
        print(f"  ? Unexpected error: {e}")

if __name__ == "__main__":
    test_fixed_groups()
    test_error_case()