#!/usr/bin/env python
"""
Check which sports have teams in the database.
"""

from app import create_app, db
from app.models import Sport, Team

def check_sports_teams():
    """Check sports and teams in the database."""
    app = create_app()
    
    with app.app_context():
        sports = Sport.query.all()
        print("Sports and team counts:")
        print("=" * 30)
        
        for sport in sports:
            teams = Team.query.filter_by(sport_id=sport.id).all()
            print(f"{sport.name}: {len(teams)} teams")
            
        print("=" * 30)

if __name__ == "__main__":
    check_sports_teams()