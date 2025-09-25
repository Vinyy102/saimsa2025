import sys
import os

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.group_stage_service import GroupStageService

def test_final_answer():
    print("Sports with exactly 4 groups and 8 teams per group")
    print("=" * 50)
    
    # These are the sports that use the 4-group structure according to the code
    four_group_sports = [
        'volleyball', 
        'volleyball_male',  # Not in our database
        'volleyball_female',  # Not in our database
        'volleyball_mixed',  # Not in our database
        'darts',
        'table_tennis_males',  # Not in our database
        'table_tennis_females',  # Not in our database
        'table_tennis_mixed'  # Not in our database
    ]
    
    # Sports we actually have in our database with team counts
    actual_sports = {
        'volleyball': 32,
        'darts': 32
    }
    
    perfect_matches = []
    
    for sport in four_group_sports:
        if sport in actual_sports:
            team_count = actual_sports[sport]
            try:
                num_groups, group_sizes = GroupStageService.calculate_group_structure(team_count, sport)
                print(f"\n{sport.upper()}:")
                print(f"  Teams: {team_count}")
                print(f"  Groups: {num_groups}")
                print(f"  Group sizes: {group_sizes}")
                
                # Check if this is exactly 4 groups with 8 teams each
                if num_groups == 4 and len(group_sizes) == 4 and all(size == 8 for size in group_sizes):
                    print(f"  >>> PERFECT MATCH: 4 groups with 8 teams each! <<<")
                    perfect_matches.append(sport)
                else:
                    print(f"  Not a perfect match")
                    
            except Exception as e:
                print(f"\n{sport.upper()}: ERROR - {e}")
    
    print(f"\n\nFINAL ANSWER:")
    print("=" * 20)
    if perfect_matches:
        print(f"The following sports have exactly 4 groups with 8 teams per group:")
        for sport in perfect_matches:
            print(f"  • {sport.capitalize()}")
    else:
        print("No sports found with exactly 4 groups and 8 teams per group.")

if __name__ == "__main__":
    test_final_answer()