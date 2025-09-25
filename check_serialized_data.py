from app import create_app
from app.services.tournament_service import TournamentService
import json

app = create_app()

with app.app_context():
    try:
        tournaments_data = TournamentService.get_tournaments_with_matches()
        print(f"Number of tournaments: {len(tournaments_data)}")
        for tournament_id, data in tournaments_data.items():
            print(f"Tournament ID: {tournament_id}")
            print(f"Tournament Name: {data['tournament']['name']}")
            print(f"Tournament Teams Type: {type(data['tournament']['teams'])}")
            print(f"Tournament Teams: {data['tournament']['teams']}")
            print(f"First Team Type: {type(data['tournament']['teams'][0]) if data['tournament']['teams'] else 'No teams'}")
            if data['tournament']['teams']:
                print(f"First Team Keys: {list(data['tournament']['teams'][0].keys())}")
            print("---")
            # Try to serialize the entire structure
            try:
                json.dumps(data)
                print("Serialization successful!")
            except Exception as e:
                print(f"Serialization failed: {e}")
            break  # Just check the first tournament
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()