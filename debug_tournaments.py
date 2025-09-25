from app import create_app
from app.services.tournament_service import TournamentService
import json

app = create_app()

with app.app_context():
    try:
        tournaments_data = TournamentService.get_tournaments_with_matches()
        print("Tournaments data structure:")
        print(f"Number of tournaments: {len(tournaments_data)}")
        
        for tournament_id, data in tournaments_data.items():
            print(f"\nTournament ID: {tournament_id}")
            print(f"Tournament keys: {data.keys()}")
            
            # Check tournament data
            tournament_info = data['tournament']
            print(f"Tournament info keys: {tournament_info.keys()}")
            print(f"Tournament teams type: {type(tournament_info['teams'])}")
            if tournament_info['teams']:
                print(f"First team type: {type(tournament_info['teams'][0])}")
                print(f"First team keys: {tournament_info['teams'][0].keys() if hasattr(tournament_info['teams'][0], 'keys') else 'Not a dict'}")
            
            # Check matches data
            matches = data['matches']
            print(f"Number of matches: {len(matches)}")
            if matches:
                print(f"First match type: {type(matches[0])}")
                print(f"First match keys: {matches[0].keys() if hasattr(matches[0], 'keys') else 'Not a dict'}")
                
            # Check all_teams data
            all_teams = data['all_teams']
            print(f"Number of all_teams: {len(all_teams)}")
            if all_teams:
                print(f"First all_team type: {type(all_teams[0])}")
                print(f"First all_team keys: {all_teams[0].keys() if hasattr(all_teams[0], 'keys') else 'Not a dict'}")
            
            # Try to serialize to JSON
            try:
                json.dumps(data, default=str)
                print("SUCCESS: Data is JSON serializable")
            except Exception as e:
                print(f"ERROR: Data is NOT JSON serializable - {e}")
                # Let's check what specific object is causing the issue
                def check_serializable(obj, path=""):
                    if isinstance(obj, dict):
                        for k, v in obj.items():
                            check_serializable(v, f"{path}.{k}")
                    elif isinstance(obj, list):
                        for i, item in enumerate(obj):
                            check_serializable(item, f"{path}[{i}]")
                    else:
                        try:
                            json.dumps(obj, default=str)
                        except Exception as e:
                            print(f"Non-serializable object at {path}: {type(obj)} - {e}")
                
                check_serializable(data)
            
            break  # Just check the first tournament
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()