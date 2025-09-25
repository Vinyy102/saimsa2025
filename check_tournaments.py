from app import create_app
from app.services.tournament_service import TournamentService

app = create_app()

with app.app_context():
    try:
        tournaments_data = TournamentService.get_tournaments_with_matches()
        print(f"Number of tournaments: {len(tournaments_data)}")
        for tournament_id, data in tournaments_data.items():
            print(f"Tournament ID: {tournament_id}")
            print(f"Tournament Name: {data['tournament']['name']}")
            print(f"Number of matches: {len(data['matches'])}")
            print(f"Number of all_teams: {len(data['all_teams'])}")
            print("---")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()