"""
Test script to verify that scheduling works without dates
"""

from app.services.scheduling_service import SchedulingService
from app.models import Venue, Match
from app import db
from datetime import datetime

def test_scheduling_without_dates():
    """Test that scheduling works without requiring dates"""
    
    # Create mock venues
    venue1 = Venue()
    venue1.id = 1
    venue1.name = "Test Venue 1"
    venue1.start_time = datetime.strptime("08:00", "%H:%M").time()
    venue1.end_time = datetime.strptime("16:00", "%H:%M").time()
    
    venue2 = Venue()
    venue2.id = 2
    venue2.name = "Test Venue 2"
    venue2.start_time = datetime.strptime("09:00", "%H:%M").time()
    venue2.end_time = datetime.strptime("17:00", "%H:%M").time()
    
    venues = [venue1, venue2]
    
    # Create mock matches
    match1 = Match()
    match1.id = 1
    match1.home_team_id = 1
    match1.away_team_id = 2
    
    match2 = Match()
    match2.id = 2
    match2.home_team_id = 3
    match2.away_team_id = 4
    
    match3 = Match()
    match3.id = 3
    match3.home_team_id = 5
    match3.away_team_id = 6
    
    matches = [match1, match2, match3]
    
    # Test scheduling without dates
    result = SchedulingService.schedule_all_matches_globally(matches, venues, None)
    
    print("Scheduling result:")
    print(f"Success: {result['success']}")
    print(f"Message: {result['message']}")
    print(f"Scheduled matches: {len(result['scheduled_matches'])}")
    
    # Verify that matches were assigned venues but no dates
    for match, venue, scheduled_time in result['scheduled_matches']:
        print(f"Match {match.id} assigned to {venue.name} with time: {scheduled_time}")
        assert match.venue_id == venue.id
        assert match.date is None  # Verify no date is set
    
    print("All tests passed! Scheduling works without dates.")

if __name__ == "__main__":
    test_scheduling_without_dates()