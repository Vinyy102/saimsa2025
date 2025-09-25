from app import create_app
from app.models import Team, Sport
from app import db

app = create_app()

with app.app_context():
    # Get soccer and netball sports
    soccer = Sport.query.filter_by(code='soccer').first()
    netball = Sport.query.filter_by(code='netball').first()
    
    if soccer and netball:
        print(f'Soccer sport ID: {soccer.id}, Netball sport ID: {netball.id}')
        
        # Create test teams
        t1 = Team(name='Soccer Team 1', coach='Coach A', sport_id=soccer.id)
        t2 = Team(name='Soccer Team 2', coach='Coach B', sport_id=soccer.id)
        t3 = Team(name='Netball Team 1', coach='Coach C', sport_id=netball.id)
        t4 = Team(name='Netball Team 2', coach='Coach D', sport_id=netball.id)
        
        db.session.add_all([t1, t2, t3, t4])
        db.session.commit()
        print('Test teams created successfully')
    else:
        print('Sports not found')