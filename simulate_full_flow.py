#!/usr/bin/env python3

import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

def simulate_full_flow():
    """Simulate the full flow of generating a tournament"""
    
    # Import after setting up path
    from app import create_app
    
    app = create_app()
    
    with app.app_context():
        from app.services.group_stage_service import GroupStageService
        from app.models import Sport, Team
        
        # Find Netball sport
        netball_sport = Sport.query.filter_by(code='netball').first()
        if not netball_sport:
            print("Netball sport not found in database")
            return
            
        print(f"Found Netball sport: {netball_sport.name} (code: {netball_sport.code})")
        
        # Get Netball teams
        netball_teams = Team.query.filter_by(sport_id=netball_sport.id).all()
        print(f"Found {len(netball_teams)} Netball teams")
        
        if len(netball_teams) < 6:
            print("Not enough teams for group stage (minimum 6 required)")
            return
            
        # Test the group structure calculation
        team_ids = [team.id for team in netball_teams]
        print(f"Testing with {len(team_ids)} teams")
        
        try:
            # This is what happens in the actual application
            num_groups, group_sizes = GroupStageService.calculate_group_structure(len(team_ids), netball_sport.code)
            print(f"Group structure: {num_groups} groups with sizes {group_sizes}")
            print(f"Total teams in groups: {sum(group_sizes)}")
            print(f"Maximum group size: {max(group_sizes) if group_sizes else 0}")
            print(f"Qualified teams (2 per group): {num_groups * 2}")
            
            # Test the full group stage generation
            print("\nTesting full group stage generation:")
            result = GroupStageService.generate_group_stage(
                team_ids=team_ids,
                venue_ids=[],
                start_date=None,
                sport_code=netball_sport.code
            )
            
            print(f"Fixtures created: {result['fixtures_created']}")
            print(f"Number of groups: {result['num_groups']}")
            print(f"Group sizes: {result['group_sizes']}")
            print(f"Groups: {len(result['groups'])}")
            
            # Show group details
            for group_name, teams in result['groups'].items():
                print(f"  Group {group_name}: {len(teams)} teams")
                for team in teams:
                    print(f"    - {team.name}")
                    
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    simulate_full_flow()