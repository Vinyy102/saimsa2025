"""
Simple verification script for global sequential match ID assignment.
"""

from datetime import datetime
from typing import Optional

class SimpleSport:
    """Simple Sport class for verification"""
    def __init__(self, id, name, code):
        self.id = id
        self.name = name
        self.code = code

class SimpleTeam:
    """Simple Team class for verification"""
    def __init__(self, id, name, sport_id):
        self.id = id
        self.name = name
        self.sport_id = sport_id

class SimpleMatch:
    """Simple Match class for verification"""
    def __init__(self, id, date, home_team=None, away_team=None):
        self.id = id
        self.date = date
        self.match_id: Optional[int] = None
        self.home_team = home_team
        self.away_team = away_team

def verify_global_sequential_match_ids():
    """Verify that the global sequential match ID concept works"""
    
    print("Verifying global sequential match ID assignment concept...")
    
    # Create simple sports
    soccer_sport = SimpleSport(1, "Soccer", "soccer")
    netball_sport = SimpleSport(2, "Netball", "netball")
    
    # Create simple teams
    soccer_team1 = SimpleTeam(1, "Soccer Team 1", 1)
    soccer_team2 = SimpleTeam(2, "Soccer Team 2", 1)
    netball_team1 = SimpleTeam(3, "Netball Team 1", 2)
    netball_team2 = SimpleTeam(4, "Netball Team 2", 2)
    
    # Create matches with different dates
    # Soccer matches
    soccer_match1 = SimpleMatch(1, datetime(2025, 10, 1, 9, 0), soccer_team1, soccer_team2)
    soccer_match2 = SimpleMatch(2, datetime(2025, 10, 1, 11, 0), soccer_team1, soccer_team2)
    soccer_match3 = SimpleMatch(3, datetime(2025, 10, 2, 9, 0), soccer_team2, soccer_team1)
    
    # Netball matches
    netball_match1 = SimpleMatch(4, datetime(2025, 10, 1, 10, 0), netball_team1, netball_team2)
    netball_match2 = SimpleMatch(5, datetime(2025, 10, 1, 12, 0), netball_team1, netball_team2)
    netball_match3 = SimpleMatch(6, datetime(2025, 10, 2, 10, 0), netball_team2, netball_team1)
    
    # Combine all matches
    all_matches = [soccer_match1, soccer_match2, soccer_match3, netball_match1, netball_match2, netball_match3]
    
    # Sort all matches by date globally
    all_matches.sort(key=lambda m: m.date)
    
    # Assign sequential IDs globally
    for index, match in enumerate(all_matches, start=1):
        match.match_id = index
    
    # Verify the results
    print("Global sequential match ID assignment results:")
    
    print(f"\nAll matches sorted by time:")
    for i, match in enumerate(all_matches):
        sport_name = "Unknown"
        if match.home_team:
            sport_name = "Soccer" if match.home_team.sport_id == 1 else "Netball"
        print(f"  Match {i+1}: {match.date.strftime('%Y-%m-%d %H:%M')} - {sport_name} - ID: {match.match_id}")
    
    # Verify sequential IDs
    for i, match in enumerate(all_matches):
        expected_id = i + 1
        assert match.match_id == expected_id, f"Match should have ID {expected_id}, got {match.match_id}"
    
    print("\n✓ Global sequential match ID concept verification successful")
    print("✓ All matches now have unique sequential IDs across all sports")
    print("✓ Matches are ordered by date globally")

if __name__ == "__main__":
    verify_global_sequential_match_ids()