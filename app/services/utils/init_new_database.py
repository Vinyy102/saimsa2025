#!/usr/bin/env python
"""
Script to initialize the new unified database structure for SAIMSA 2025.
This creates a single database with proper relationships between tables.
"""

import os
import sys
from app import create_app, db
from app.models import Sport, Admin

def init_database():
    """Initialize the new database structure"""
    # Create the Flask app context
    app = create_app()
    
    with app.app_context():
        # Drop all tables first
        db.drop_all()
        print("All existing tables dropped!")
        
        # Create all tables with new schema
        db.create_all()
        print("All tables created successfully with new schema!")
        
        # Add default sports
        default_sports = [
            ('soccer', 'Soccer', 'Association football'),
            ('netball', 'Netball', 'Netball sport'),
            ('volleyball', 'Volleyball', 'Volleyball sport'),
            ('darts', 'Darts', 'Darts game'),
            ('snooker', 'Snooker', 'Snooker game'),
        ]
        
        for code, name, description in default_sports:
            sport = Sport(code=code, name=name, description=description)
            db.session.add(sport)
        
        db.session.commit()
        print("Default sports added!")
        
        # Create Head Admin
        head_admin = Admin()
        head_admin.username = 'admin'
        head_admin.email = 'admin@saimsa2025.local'
        head_admin.admin_type = 'head'
        head_admin.set_password('admin123')
        db.session.add(head_admin)
        db.session.commit()
        print("Head admin created with username 'admin' and password 'admin123'")

if __name__ == '__main__':
    init_database()
    print("Database initialization completed!")