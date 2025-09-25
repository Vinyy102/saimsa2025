from app import create_app
from app.services.tournament_service import TournamentService
import json

app = create_app()

with app.app_context():
    try:
        # This mimics exactly what happens in the route
        tournaments_data = TournamentService.get_tournaments_with_matches()
        
        # This is what happens in the template
        try:
            # Try to serialize the data as it would be in the template
            json_str = json.dumps(tournaments_data)
            print("Template serialization successful!")
            print("JSON length:", len(json_str))
        except Exception as e:
            print(f"Template serialization failed: {e}")
            # Let's try to find exactly where the issue is
            def find_non_serializable(obj, path="root"):
                if isinstance(obj, dict):
                    for key, value in obj.items():
                        find_non_serializable(value, f"{path}.{key}")
                elif isinstance(obj, list):
                    for i, item in enumerate(obj):
                        find_non_serializable(item, f"{path}[{i}]")
                else:
                    try:
                        json.dumps(obj)
                    except Exception as e:
                        print(f"Non-serializable object at {path}: {type(obj)} - {obj}")
                        print(f"Error: {e}")
                        
            find_non_serializable(tournaments_data)
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()