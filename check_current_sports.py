#!/usr/bin/env python3
"""
Script to check current sports in the database
"""
import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app
from app.models import Sport

def check_current_sports():
    app = create_app()
    
    with app.app_context():
        sports = Sport.query.all()
        print(f"Found {len(sports)} sports in database:")
        for sport in sports:
            print(f"  - {sport.name} (code: {sport.code})")
        return sports

if __name__ == "__main__":
    check_current_sports()