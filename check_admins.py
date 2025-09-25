#!/usr/bin/env python3
"""
Script to check admins in the database
"""

import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

def check_admins():
    """Check admins in the database"""
    print("=== CHECKING ADMINS IN DATABASE ===")
    
    try:
        # Import and initialize the app
        from app import create_app
        app = create_app()
        
        with app.app_context():
            # Import required modules
            from app.models import Admin
            
            admins = Admin.query.all()
            print(f"Admins in database: {len(admins)}")
            
            for admin in admins:
                print(f"  ID: {admin.id}, Username: {admin.username}, Type: {admin.admin_type}")
            
            print("=== ADMIN CHECK COMPLETE ===")
            
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_admins()