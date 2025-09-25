from app import create_app
from app.services.tournament_service import TournamentService
from app.group_stage_service import GroupStageService

app = create_app()

with app.app_context():
    try:
        tournaments_data = TournamentService.get_tournaments_with_matches()
        print(f"Number of tournaments: {len(tournaments_data)}")
        
        # Get standings for each tournament
        tournament_standings = {}
        for tournament_id, tournament_data in tournaments_data.items():
            standings = GroupStageService.get_group_standings(tournament_id)
            tournament_standings[tournament_id] = standings
            print(f"Tournament ID: {tournament_id}")
            print(f"Standings: {standings}")
            print("---")
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()