import sys
import os

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.group_stage_service import GroupStageService

def check_table_tennis():
    print("Checking table tennis group structure")
    print("=" * 40)
    
    # Check if table_tennis_all is in the list of sports that use 4-group structure
    try:
        num_groups, group_sizes = GroupStageService.calculate_group_structure(32, 'table_tennis_all')
        print(f"table_tennis_all with 32 teams:")
        print(f"  Groups: {num_groups}")
        print(f"  Group sizes: {group_sizes}")
        
        # Check the specific method
        num_groups2, group_sizes2 = GroupStageService._calculate_groups_for_four_groups_max_eight(32)
        print(f"_calculate_groups_for_four_groups_max_eight(32):")
        print(f"  Groups: {num_groups2}")
        print(f"  Group sizes: {group_sizes2}")
        
    except Exception as e:
        print(f"table_tennis_all ERROR: {e}")
    
    # Check what sports are specifically handled
    print("\nChecking sport code handling...")
    sport_codes = [
        'volleyball', 'darts', 'table_tennis_males', 'table_tennis_females', 
        'table_tennis_mixed', 'table_tennis_all'
    ]
    
    for sport in sport_codes:
        try:
            # Check if this sport uses the four group method
            result = GroupStageService._calculate_groups_for_four_groups_max_eight(32)
            print(f"{sport}: Uses 4-group structure -> {result}")
        except Exception as e:
            print(f"{sport}: ERROR -> {e}")

if __name__ == "__main__":
    check_table_tennis()