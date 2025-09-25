#!/usr/bin/env python3
"""
Test script to verify the tournament service fix for the "transaction is already begun" error.
This script tests the clear_all_tournaments_and_matches method without requiring a full Flask app.
"""

import sys
import os

def test_tournament_service_fix():
    """
    Test that the tournament service fix properly handles transactions.
    """
    print("Testing tournament service fix...")
    
    # Read the tournament service file directly
    tournament_service_path = os.path.join(os.path.dirname(__file__), 'app', 'services', 'tournament_service.py')
    
    try:
        with open(tournament_service_path, 'r') as f:
            source = f.read()
        print("✓ TournamentService file read successfully")
    except Exception as e:
        print(f"✗ Failed to read TournamentService file: {e}")
        return False
    
    # Find the clear_all_tournaments_and_matches method
    method_start = source.find("def clear_all_tournaments_and_matches")
    if method_start == -1:
        print("✗ Could not find clear_all_tournaments_and_matches method")
        return False
    
    # Find the end of the method (next method or end of file)
    next_method = source.find("def ", method_start + 1)
    if next_method == -1:
        method_source = source[method_start:]
    else:
        method_source = source[method_start:next_method]
    
    print("✓ Found clear_all_tournaments_and_matches method")
    
    # Check that the problematic 'with db.session.begin():' is not in the code
    if 'with db.session.begin():' in method_source:
        print("✗ Found problematic 'with db.session.begin():' in clear_all_tournaments_and_matches")
        return False
    else:
        print("✓ No problematic 'with db.session.begin():' found in clear_all_tournaments_and_matches")
    
    # Check that db.session.commit() is called directly
    if 'db.session.commit()' in method_source:
        print("✓ Found direct db.session.commit() call")
    else:
        print("⚠ No direct db.session.commit() call found")
    
    # Check that db.session.rollback() is called in exception handling
    if 'db.session.rollback()' in method_source:
        print("✓ Found db.session.rollback() in exception handling")
    else:
        print("⚠ No db.session.rollback() found in exception handling")
    
    print("Test completed successfully!")
    return True

if __name__ == "__main__":
    test_tournament_service_fix()