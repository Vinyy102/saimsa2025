import sys
import os

# Add the current directory to the path
sys.path.append(os.path.dirname(__file__))

# Import the group stage service
from app.services.group_stage_service import GroupStageService

def test_specific_sports():
    """Test group structure for specific sports"""
    sports = ['soccer', 'netball', 'snooker', 'snooker_doubles']
    
    # Test with different team counts
    team_counts = [8, 14, 16, 21, 28, 35, 42, 49, 56]
    
    for sport in sports:
        print(f"\n=== {sport.upper()} ===")
        for teams in team_counts:
            try:
                num_groups, group_sizes = GroupStageService.calculate_group_structure(teams, sport)
                total_in_groups = sum(group_sizes)
                qualified = num_groups * 2
                
                print(f"Teams: {teams:2d} | Groups: {num_groups:2d} | Sizes: {group_sizes} | Qualified: {qualified:2d} | Valid: {total_in_groups == teams}")
            except Exception as e:
                print(f"Teams: {teams:2d} | ERROR: {e}")

if __name__ == "__main__":
    test_specific_sports()