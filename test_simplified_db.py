#!/usr/bin/env python3
"""
Script to test the simplified database by adding sample data.
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app, db

def test_simplified_db():
    """Test the simplified database by adding sample data"""
    app = create_app()
    
    with app.app_context():
        print("Testing simplified database structure...")
        print("=" * 50)
        
        # Add sample data to each table using raw SQL
        print("Adding sample data...")
        
        # Add sample sport
        db.session.execute(db.text("""
            INSERT INTO sports (name) VALUES ('Soccer')
        """))
        
        # Add sample team
        db.session.execute(db.text("""
            INSERT INTO teams (name) VALUES ('Team A')
        """))
        
        # Add sample tournament
        db.session.execute(db.text("""
            INSERT INTO tournaments (name) VALUES ('Championship 2025')
        """))
        
        # Add sample venue
        db.session.execute(db.text("""
            INSERT INTO venues (name) VALUES ('Stadium 1')
        """))
        
        # Add sample match
        db.session.execute(db.text("""
            INSERT INTO matches (name) VALUES ('Match 1')
        """))
        
        # Add sample admin
        db.session.execute(db.text("""
            INSERT INTO admins (name) VALUES ('Admin User')
        """))
        
        # Add sample audit log
        db.session.execute(db.text("""
            INSERT INTO audit_logs (name) VALUES ('Log Entry 1')
        """))
        
        # Commit the changes
        db.session.commit()
        
        print("Sample data added successfully!")
        
        # Verify data was added
        print("\nVerifying data...")
        
        # Check sports
        result = db.session.execute(db.text("SELECT * FROM sports"))
        sports = result.fetchall()
        print(f"Sports: {len(sports)} records")
        for sport in sports:
            print(f"  - ID: {sport[0]}, Name: {sport[1]}, Created: {sport[2]}")
        
        # Check teams
        result = db.session.execute(db.text("SELECT * FROM teams"))
        teams = result.fetchall()
        print(f"Teams: {len(teams)} records")
        for team in teams:
            print(f"  - ID: {team[0]}, Name: {team[1]}, Created: {team[2]}")
        
        # Check tournaments
        result = db.session.execute(db.text("SELECT * FROM tournaments"))
        tournaments = result.fetchall()
        print(f"Tournaments: {len(tournaments)} records")
        for tournament in tournaments:
            print(f"  - ID: {tournament[0]}, Name: {tournament[1]}, Created: {tournament[2]}")
        
        print("\nDatabase test completed successfully!")

if __name__ == "__main__":
    test_simplified_db()