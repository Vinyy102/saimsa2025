#!/usr/bin/env python3

import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

def test_venue_assignment():
    """Test the venue assignment functionality"""
    
    # Import after setting up path
    from app import create_app
    
    app = create_app()
    
    # Create a test client
    with app.test_client() as client:
        with app.app_context():
            from app.models import Match, Venue
            from app import db
            import random
            from datetime import datetime
            
            # Check if we have matches without venues
            matches_without_venues = Match.query.filter(
                Match.status == 'scheduled',
                Match.venue_id.is_(None)
            ).all()
            
            print(f"Found {len(matches_without_venues)} matches without venues")
            
            if matches_without_venues:
                # Get all active venues
                venues = Venue.query.filter_by(is_active=True).all()
                
                if venues:
                    print(f"Found {len(venues)} active venues")
                    
                    # Assign venues to matches using round-robin distribution for even allocation
                    assigned_count = 0
                    venue_usage = {venue.id: 0 for venue in venues}  # Track usage count per venue
                    
                    # Get current match counts per venue to ensure even distribution
                    for venue in venues:
                        current_matches = Match.query.filter_by(venue_id=venue.id).count()
                        venue_usage[venue.id] = current_matches
                    
                    # Sort matches by date to maintain chronological order
                    sorted_matches = sorted(matches_without_venues, key=lambda m: m.date if m.date else datetime.min)
                    
                    # Assign venues using round-robin approach based on current usage
                    for match in sorted_matches:
                        # Select venue with least current usage
                        selected_venue = min(venues, key=lambda v: venue_usage[v.id])
                        match.venue_id = selected_venue.id
                        match.location = selected_venue.name
                        venue_usage[selected_venue.id] += 1
                        assigned_count += 1
                    
                    db.session.commit()
                    print(f"Successfully assigned venues to {assigned_count} matches")
                else:
                    print("No active venues found")
            else:
                print("No matches found that need venue assignment")

if __name__ == "__main__":
    test_venue_assignment()