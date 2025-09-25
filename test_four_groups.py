import sys
import os

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.group_stage_service import GroupStageService

def test_four_group_sports():
    print("Testing which sports would have 4 groups with 8 teams per group")
    print("=" * 60)
    
    # Test sports that use the 4-group structure
    four_group_sports = [
        'volleyball',
        'darts',
        'table_tennis_males',
        'table_tennis_females',
        'table_tennis_mixed',
        'table_tennis_all'
    ]
    
    # Test with the team counts we have
    sport_team_counts = {
        'volleyball': 32,
        'darts': 32,
        'table_tennis_all': 32
    }
    
    for sport in four_group_sports:
        if sport in sport_team_counts:
            team_count = sport_team_counts[sport]
            try:
                num_groups, group_sizes = GroupStageService._calculate_groups_for_four_groups_max_eight(team_count)
                print(f"\n{sport.upper()}:")
                print(f"  Teams: {team_count}")
                print(f"  Groups: {num_groups}")
                print(f"  Group sizes: {group_sizes}")
                print(f"  All groups have 8 teams: {all(size == 8 for size in group_sizes)}")
                if all(size == 8 for size in group_sizes):
                    print(f"  >>> This sport has exactly 4 groups with 8 teams each! <<<")
            except Exception as e:
                print(f"\n{sport.upper()}: ERROR - {e}")

if __name__ == "__main__":
    test_four_group_sports()