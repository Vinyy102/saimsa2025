#!/usr/bin/env python3
"""
Check the values of bracket_position in the database
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set up Flask app context
from app import create_app, db
from app.models import Match

def check_bracket_positions():
    app = create_app()
    
    with app.app_context():
        # Get matches with bracket_position set
        matches = Match.query.filter(Match.bracket_position.isnot(None)).limit(10).all()
        
        print("Bracket position values:")
        for match in matches:
            print(f"  Match {match.id}: bracket_position={match.bracket_position} (type: {type(match.bracket_position)})")

if __name__ == "__main__":
    check_bracket_positions()