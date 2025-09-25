from app import create_app
from app.services.tournament_service import TournamentService
from app.group_stage_service import GroupStageService
import json

app = create_app()

with app.app_context():
    try:
        # This mimics exactly what happens in the route
        tournaments_data = TournamentService.get_tournaments_with_matches()
        
        # Get standings for each tournament
        tournament_standings = {}
        tournament_progress = {}
        tournament_power_of_2_status = {}
        
        for tournament_id, tournament_data in tournaments_data.items():
            tournament_standings[tournament_id] = GroupStageService.get_group_standings(tournament_id)
            tournament_progress[tournament_id] = GroupStageService.get_tournament_progress(tournament_id)
            
            # Check power of 2 status
            from app.services.knockout_service import KnockoutService
            standings = tournament_standings[tournament_id]
            qualified_count = 0
            for group_standings in standings.values():
                qualified_count += min(2, len(group_standings))
            tournament_power_of_2_status[tournament_id] = KnockoutService.is_power_of_2(qualified_count) if qualified_count > 0 else False
        
        # Create progress object
        progress = {
            'group_stage_complete': any(t.get('group_stage_complete', False) for t in tournament_progress.values()),
            'group_matches_completed': sum(t.get('completed_group_matches', 0) for t in tournament_progress.values()),
            'total_group_matches': sum(t.get('group_matches', 0) for t in tournament_progress.values()),
            'knockout_matches': sum(t.get('knockout_matches', 0) for t in tournament_progress.values()),
            'knockout_matches_completed': sum(t.get('completed_knockout_matches', 0) for t in tournament_progress.values()),
            'current_knockout_round': 0,
            'champion': None,
            'tournament_started': any(t.get('total_matches', 0) > 0 for t in tournament_progress.values()),
            'tournament_complete': any(t.get('tournament_complete', False) for t in tournament_progress.values())
        }
        
        qualified_teams_count = sum(
            min(2, len(group_standings)) 
            for standings in tournament_standings.values() 
            for group_standings in standings.values()
        )
        
        is_power_of_2_bracket = False
        if qualified_teams_count > 0:
            from app.services.knockout_service import KnockoutService
            is_power_of_2_bracket = KnockoutService.is_power_of_2(qualified_teams_count)
        
        # Test serialization of all data that would be passed to template
        template_data = {
            'tournaments_data': tournaments_data,
            'tournament_standings': tournament_standings,
            'tournament_progress': tournament_progress,
            'tournament_power_of_2_status': tournament_power_of_2_status,
            'group_matches': {},
            'standings': {},
            'progress': progress,
            'qualified_teams_count': qualified_teams_count,
            'is_power_of_2_bracket': is_power_of_2_bracket
        }
        
        # Try to serialize all template data
        try:
            json_str = json.dumps(template_data)
            print("Template data serialization successful!")
            print("JSON length:", len(json_str))
            print("All data is now properly serialized and should work in the template!")
        except Exception as e:
            print(f"Template data serialization failed: {e}")
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()