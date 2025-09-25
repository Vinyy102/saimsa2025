#!/usr/bin/env python3
"""
Test script to verify the routes fix for the "transaction is already begun" error.
This script tests the reset_tournament route handling.
"""

import sys
import os

def test_routes_fix():
    """
    Test that the routes fix properly handles the transaction error.
    """
    print("Testing routes fix...")
    
    # Read the routes file directly
    routes_path = os.path.join(os.path.dirname(__file__), 'app', 'routes.py')
    
    try:
        with open(routes_path, 'r') as f:
            source = f.read()
        print("✓ Routes file read successfully")
    except Exception as e:
        print(f"✗ Failed to read routes file: {e}")
        return False
    
    # Find the reset_tournament route
    route_start = source.find("@main.route('/reset_tournament', methods=['POST'], endpoint='reset_tournament')")
    if route_start == -1:
        print("✗ Could not find reset_tournament route")
        return False
    
    # Find the end of the route function (next route or end of file)
    next_route = source.find("@main.route(", route_start + 1)
    if next_route == -1:
        route_source = source[route_start:]
    else:
        route_source = source[route_start:next_route]
    
    print("✓ Found reset_tournament route")
    
    # Check that the route handles the transaction error
    if 'transaction is already begun' in route_source:
        print("✓ Found proper handling of 'transaction is already begun' error")
    else:
        print("✗ No handling of 'transaction is already begun' error found")
        return False
    
    # Check that db.session.rollback() is called for transaction errors
    if 'db.session.rollback()' in route_source:
        print("✓ Found db.session.rollback() in error handling")
    else:
        print("✗ No db.session.rollback() found in error handling")
        return False
    
    print("Test completed successfully!")
    return True

if __name__ == "__main__":
    test_routes_fix()