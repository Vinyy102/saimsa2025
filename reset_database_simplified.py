#!/usr/bin/env python3
"""
Script to reset the database with simplified structure containing only id, name, and created_at fields.
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app, db

def reset_database_simplified():
    """Reset the database with simplified structure"""
    app = create_app()
    
    with app.app_context():
        print("Resetting database with simplified structure...")
        print("=" * 50)
        
        # Drop all existing tables
        print("Dropping all existing tables...")
        db.drop_all()
        
        # Create all tables with simplified structure
        print("Creating tables with simplified structure...")
        db.create_all()
        
        print("Database reset completed successfully!")
        print("\nNew database structure:")
        print("- Sports table: id, name, created_at")
        print("- Teams table: id, name, created_at")
        print("- Tournaments table: id, name, created_at")
        print("- Venues table: id, name, created_at")
        print("- Matches table: id, name, created_at")
        print("- Admins table: id, name, created_at")
        print("- AuditLogs table: id, name, created_at")

if __name__ == "__main__":
    print("WARNING: This will completely erase all data in the database!")
    confirm = input("Are you sure you want to proceed? Type 'YES' to confirm: ")
    
    if confirm == 'YES':
        reset_database_simplified()
    else:
        print("Operation cancelled.")