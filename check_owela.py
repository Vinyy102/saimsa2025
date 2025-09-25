from app import create_app
from app.models import Sport

def check_owela():
    app = create_app()
    with app.app_context():
        sport = Sport.query.filter_by(code='owela').first()
        if sport:
            print(f"Owela: {sport.name}")
            print(f"Description: {sport.description}")
        else:
            print("Owela sport not found in database")

if __name__ == "__main__":
    check_owela()