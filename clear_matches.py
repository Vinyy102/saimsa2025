from app import create_app, db
from app.models import Match

app = create_app()

with app.app_context():
    Match.query.delete()
    db.session.commit()
    print('Cleared all matches')