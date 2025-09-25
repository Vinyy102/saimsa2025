from app import create_app, db
from app.models import Sport

app = create_app()

with app.app_context():
    sports = Sport.query.all()
    print('Available sports:')
    for sport in sports:
        print(f'- {sport.name} (code: {sport.code})')