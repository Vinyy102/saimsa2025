from app import create_app, db
from app.models import Tournament

app = create_app()

with app.app_context():
    # First clear the teams relationship
    tournaments = Tournament.query.all()
    for tournament in tournaments:
        tournament.teams.clear()
    db.session.commit()
    
    # Then delete all tournaments
    Tournament.query.delete()
    db.session.commit()
    print('Cleared all tournaments')