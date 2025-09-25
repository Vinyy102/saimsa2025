#!/usr/bin/env python3
"""
Script to completely reset the database with simplified structure.
This will erase all data and create tables with only id, name, and created_at fields.
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app, db
from datetime import datetime

def reset_to_simplified():
    """Completely reset database with simplified structure"""
    app = create_app()
    
    with app.app_context():
        print("Completely resetting database with simplified structure...")
        print("=" * 60)
        
        # Drop all existing tables
        print("Dropping all existing tables...")
        db.drop_all()
        print("All tables dropped successfully!")
        
        # Create simplified table structure using raw SQL for full control
        print("Creating simplified tables...")
        
        # Sports table
        db.session.execute(db.text("""
            CREATE TABLE sports (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Teams table
        db.session.execute(db.text("""
            CREATE TABLE teams (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Tournaments table
        db.session.execute(db.text("""
            CREATE TABLE tournaments (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Venues table
        db.session.execute(db.text("""
            CREATE TABLE venues (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Matches table
        db.session.execute(db.text("""
            CREATE TABLE matches (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Admins table
        db.session.execute(db.text("""
            CREATE TABLE admins (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Audit logs table
        db.session.execute(db.text("""
            CREATE TABLE audit_logs (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        
        # Commit the changes
        db.session.commit()
        
        print("Simplified database structure created successfully!")
        print("\nNew database structure:")
        print("- All tables now contain only: id, name, created_at")
        print("- All existing data has been erased")
        print("- All relationships and additional fields have been removed")

if __name__ == "__main__":
    print("WARNING: This will COMPLETELY ERASE your database!")
    print("All data will be permanently lost!")
    confirm = input("\nAre you absolutely sure? Type 'RESET' to confirm: ")
    
    if confirm == 'RESET':
        reset_to_simplified()
        print("\nDatabase reset completed successfully!")
    else:
        print("Reset cancelled.")