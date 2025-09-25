from app import create_app
from app.models import Venue, Sport

app = create_app()

with app.app_context():
    try:
        # Test the specific query that was failing - using ORM
        venues = Venue.query.join(Sport).order_by(Venue.name).all()
        print(f'Successfully executed venue query with ORM, retrieved {len(venues)} venues')
        
        # Print first few venues
        for venue in venues[:3]:
            print(f"Venue: {venue.name}, Sport ID: {venue.sport_id}")
            
    except Exception as e:
        print(f'Error: {e}')
        import traceback
        traceback.print_exc()