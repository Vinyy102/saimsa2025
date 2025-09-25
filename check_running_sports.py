#!/usr/bin/env python3
"""
Script to check if running sports exist in the database
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import Sport

def check_running_sports():
    app = create_app()
    
    with app.app_context():
        # Check for specific running sports
        running_sports = [
            "10KM ROAD RUNNING",
            "21KM ROAD RUNNING",
            "5KM FUN WALK",
            "AEROBATHON"
        ]
        
        print("Checking for running sports in database:")
        print("=" * 50)
        
        for sport_name in running_sports:
            sport = Sport.query.filter_by(name=sport_name.upper()).first()
            if sport:
                print(f"✓ Found: {sport.name} (code: {sport.code})")
            else:
                print(f"✗ Not found: {sport_name}")
        
        # Also check what running-related sports we have
        print("\nAll sports in database:")
        print("=" * 30)
        all_sports = Sport.query.all()
        for sport in all_sports:
            print(f"- {sport.name} (code: {sport.code})")

if __name__ == "__main__":
    check_running_sports()