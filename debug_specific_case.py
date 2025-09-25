#!/usr/bin/env python3

import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

def debug_specific_case():
    """Debug the specific case that the user reported"""
    
    # Import after setting up path
    from app.services.group_stage_service import GroupStageService
    
    # Test the specific case: Netball with 9 teams
    print("Testing Netball with 9 teams:")
    try:
        num_groups, group_sizes = GroupStageService.calculate_group_structure(9, 'netball')
        print(f"  Groups: {num_groups}")
        print(f"  Sizes: {group_sizes}")
        print(f"  Total teams: {sum(group_sizes)}")
        print(f"  Max size: {max(group_sizes) if group_sizes else 0}")
    except Exception as e:
        print(f"  Error: {e}")
    
    # Test with different sports
    print("\nTesting with different sports (9 teams each):")
    sports = ['soccer', 'netball', 'snooker', 'snooker_doubles']
    for sport in sports:
        try:
            num_groups, group_sizes = GroupStageService.calculate_group_structure(9, sport)
            print(f"  {sport}: {num_groups} groups, sizes {group_sizes}")
        except Exception as e:
            print(f"  {sport}: Error - {e}")

if __name__ == "__main__":
    debug_specific_case()