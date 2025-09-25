import sys
import os

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.group_stage_service import GroupStageService

def test_all_sports_group_structures():
    print("Testing group structures for all sports")
    print("=" * 50)
    
    # Test various team counts with different sports
    test_cases = [
        # Sports that use 4-group structure
        (32, 'volleyball'),
        (32, 'darts'),
        (32, 'table_tennis_all'),
        
        # Check if any other sports with 32 teams would use 4-group structure
        (32, 'soccer'),
        (32, 'netball'),
        
        # Test other possible team counts that could result in 4 groups of 8
        (33, 'volleyball'),
        (34, 'volleyball'),
        (35, 'volleyball'),
        (36, 'volleyball'),
    ]
    
    for team_count, sport in test_cases:
        try:
            num_groups, group_sizes = GroupStageService.calculate_group_structure(team_count, sport)
            total_teams = sum(group_sizes)
            max_size = max(group_sizes) if group_sizes else 0
            
            print(f"\n{sport.upper()} with {team_count} teams:")
            print(f"  Groups: {num_groups}")
            print(f"  Group sizes: {group_sizes}")
            print(f"  Total teams: {total_teams}")
            print(f"  Max group size: {max_size}")
            
            # Check if this is exactly 4 groups with 8 teams each
            if num_groups == 4 and len(group_sizes) == 4 and all(size == 8 for size in group_sizes):
                print(f"  >>> PERFECT MATCH: 4 groups with 8 teams each! <<<")
                
        except Exception as e:
            print(f"\n{sport.upper()} with {team_count} teams: ERROR - {e}")

if __name__ == "__main__":
    test_all_sports_group_structures()