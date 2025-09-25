#!/usr/bin/env python
"""
Initialize test database for Excel upload testing.
"""

from app import create_app, db
from app.models import Sport

def init_test_database():
    """Initialize the test database with required tables and sample data."""
    app = create_app()
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("Database tables created successfully.")
        
        # Add sample sports if they don't exist
        sample_sports = [
            {'code': 'netball', 'name': 'Netball'},
            {'code': 'soccer', 'name': 'Soccer'},
            {'code': 'darts', 'name': 'Darts'},
        ]
        
        for sport_data in sample_sports:
            existing_sport = Sport.query.filter_by(code=sport_data['code']).first()
            if not existing_sport:
                sport = Sport(
                    code=sport_data['code'],
                    name=sport_data['name']
                )
                db.session.add(sport)
                print(f"Added sport: {sport_data['name']} ({sport_data['code']})")
        
        db.session.commit()
        print("Sample sports added to database.")
        
        # Verify the sports were added
        sports = Sport.query.all()
        print(f"\nTotal sports in database: {len(sports)}")
        for sport in sports:
            print(f"  - {sport.name} ({sport.code})")

if __name__ == '__main__':
    init_test_database()