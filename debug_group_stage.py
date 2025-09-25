#!/usr/bin/env python3

import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

def debug_group_stage():
    """Debug the group stage generation for different sports"""
    
    # Import after setting up path
    from app import create_app
    
    app = create_app()
    
    with app.app_context():
        from app.services.group_stage_service import GroupStageService
        from app.models import Sport, Team
        
        # Check sports in database
        sports = Sport.query.all()
        print(f"Found {len(sports)} sports in database:")
        
        for sport in sports:
            print(f"  - {sport.name}: {sport.code}")
            
            # Get teams for this sport
            teams = Team.query.filter_by(sport_id=sport.id).all()
            print(f"    Teams: {len(teams)}")
            
            if len(teams) >= 6:
                try:
                    # Test group structure calculation
                    num_groups, group_sizes = GroupStageService.calculate_group_structure(len(teams), sport.code)
                    print(f"    Group structure: {num_groups} groups with sizes {group_sizes}")
                except Exception as e:
                    print(f"    Error: {e}")
            print()

if __name__ == "__main__":
    debug_group_stage()