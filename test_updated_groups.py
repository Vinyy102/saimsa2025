import sys
import os

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.group_stage_service import GroupStageService

def test_updated_groups():
    print("Testing updated group structures")
    print("=" * 40)
    
    # Test sports that should now use the 4-group structure
    test_sports = [
        'volleyball',
        'volleyball_male',
        'volleyball_female',
        'volleyball_mixed',
        'darts',
        'table_tennis_males',
        'table_tennis_females',
        'table_tennis_mixed',
        'soccer_40plus'
    ]
    
    # Test with 32 teams (should give 4 groups of 8)
    team_count = 32
    
    for sport in test_sports:
        try:
            num_groups, group_sizes = GroupStageService.calculate_group_structure(team_count, sport)
            print(f"\n{sport.upper()}:")
            print(f"  Teams: {team_count}")
            print(f"  Groups: {num_groups}")
            print(f"  Group sizes: {group_sizes}")
            
            # Check if this is exactly 4 groups with 8 teams each
            if num_groups == 4 and len(group_sizes) == 4 and all(size == 8 for size in group_sizes):
                print(f"  >>> PERFECT: 4 groups with 8 teams each! <<<")
            else:
                print(f"  Not perfect match")
                
        except Exception as e:
            print(f"\n{sport.upper()}: ERROR - {e}")
    
    # Test with more than 32 teams to make sure the 8-team limit is enforced
    print(f"\n\nTesting with 33 teams (should fail for 8-team limit):")
    for sport in ['volleyball', 'soccer_40plus']:
        try:
            num_groups, group_sizes = GroupStageService.calculate_group_structure(33, sport)
            print(f"\n{sport.upper()} with 33 teams:")
            print(f"  Groups: {num_groups}")
            print(f"  Group sizes: {group_sizes}")
            print(f"  Max group size: {max(group_sizes)}")
        except Exception as e:
            print(f"\n{sport.upper()} with 33 teams: ERROR - {e}")

if __name__ == "__main__":
    test_updated_groups()