from app import create_app
from app.services.tournament_service import TournamentService
import json

app = create_app()

with app.app_context():
    try:
        tournaments_data = TournamentService.get_tournaments_with_matches()
        print(f"Number of tournaments: {len(tournaments_data)}")
        
        # Let's examine the structure more carefully
        for tournament_id, data in tournaments_data.items():
            print(f"Tournament ID: {tournament_id}")
            print(f"Tournament Name: {data['tournament']['name']}")
            
            # Check the tournament structure
            print("Tournament keys:", list(data['tournament'].keys()))
            
            # Check sport serialization
            print("Sport data:", data['tournament']['sport'])
            print("Sport type:", type(data['tournament']['sport']))
            
            # Check teams serialization
            print("Teams data:", data['tournament']['teams'][:2])  # First 2 teams
            print("Teams type:", type(data['tournament']['teams']))
            if data['tournament']['teams']:
                print("First team type:", type(data['tournament']['teams'][0]))
                
            # Check matches serialization
            print("Matches data:", data['matches'][:2])  # First 2 matches
            print("Matches type:", type(data['matches']))
            if data['matches']:
                print("First match type:", type(data['matches'][0]))
                
            # Check all_teams serialization
            print("All teams data:", data['all_teams'][:2])  # First 2 teams
            print("All teams type:", type(data['all_teams']))
            if data['all_teams']:
                print("First all_team type:", type(data['all_teams'][0]))
            
            # Try to serialize the entire structure to JSON
            try:
                json_str = json.dumps(data, default=str)
                print("Full serialization successful!")
                print("JSON length:", len(json_str))
            except Exception as e:
                print(f"Full serialization failed: {e}")
                # Try to serialize each part separately to find the issue
                for key, value in data.items():
                    try:
                        json.dumps(value, default=str)
                        print(f"  {key}: OK")
                    except Exception as e2:
                        print(f"  {key}: FAILED - {e2}")
                        # Dig deeper into the failed part
                        if isinstance(value, dict):
                            for subkey, subvalue in value.items():
                                try:
                                    json.dumps(subvalue, default=str)
                                    print(f"    {subkey}: OK")
                                except Exception as e3:
                                    print(f"    {subkey}: FAILED - {e3}")
                        elif isinstance(value, list):
                            for i, item in enumerate(value[:3]):  # Check first 3 items
                                try:
                                    json.dumps(item, default=str)
                                    print(f"    Item {i}: OK")
                                except Exception as e3:
                                    print(f"    Item {i}: FAILED - {e3}")
                                    print(f"    Item {i} content: {item}")
            break  # Just check the first tournament
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()