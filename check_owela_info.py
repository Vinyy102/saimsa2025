from app import create_app
from app.models import Sport

def check_owela_info():
    app = create_app()
    with app.app_context():
        # Get all sports
        sports = Sport.query.all()
        
        # Find owela
        owela_sports = [s for s in sports if 'owela' in s.code.lower() or 'owela' in s.name.lower()]
        
        if owela_sports:
            print("Owela sports found in database:")
            for sport in owela_sports:
                print(f"  Code: {sport.code}")
                print(f"  Name: {sport.name}")
                print(f"  Description: {sport.description}")
                print()
        else:
            print("No owela sports found in database")
            print("\nAll sports in database:")
            for sport in sports:
                print(f"  {sport.code}: {sport.name}")

if __name__ == "__main__":
    check_owela_info()