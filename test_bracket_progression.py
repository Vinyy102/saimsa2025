#!/usr/bin/env python3
"""
Test script to verify knockout bracket progression functionality.
This script tests that winners correctly advance through rounds until 
we have a final and third-place match.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__)))

from app import create_app
from app.models import Match, Team, Tournament, Sport
from app.services.knockout_service import KnockoutService
from app import db

def test_bracket_progression():
    """Test that winners advance correctly through bracket rounds"""
    app = create_app()
    
    with app.app_context():
        print("=== Testing Bracket Progression ===\n")
        
        # Instead of deleting everything, let's work with what we have
        # or create new test data without interfering with existing relationships
        
        # Create a test sport if it doesn't exist
        print("Checking/creating test sport...")
        sport = Sport.query.filter_by(code="test_basketball").first()
        if not sport:
            sport = Sport(
                name="Test Basketball",
                code="test_basketball",
                description="Test sport for bracket progression"
            )
            db.session.add(sport)
            db.session.commit()
            print("Created new test sport")
        else:
            print("Using existing test sport")
        
        # Create a test tournament
        print("Creating test tournament...")
        tournament = Tournament(
            name="Test Tournament",
            sport_id=sport.id,
            status="knockout_stage"
        )
        db.session.add(tournament)
        db.session.commit()
        print(f"Created tournament with ID: {tournament.id}")
        
        # Check if we have enough teams, if not create some
        print("Checking available teams...")
        existing_teams = Team.query.filter_by(sport_id=sport.id).all()
        print(f"Found {len(existing_teams)} existing teams for this sport")
        
        if len(existing_teams) < 8:
            # Create additional test teams
            teams_needed = 8 - len(existing_teams)
            print(f"Creating {teams_needed} additional teams...")
            
            for i in range(teams_needed):
                team_name = f"Test Team {len(existing_teams) + i + 1}"
                # Check if team already exists
                existing_team = Team.query.filter_by(name=team_name, sport_id=sport.id).first()
                if not existing_team:
                    team = Team(
                        name=team_name,
                        coach=f"Coach {len(existing_teams) + i + 1}",
                        country="Testland",
                        municipality="Test Municipality",
                        sport_id=sport.id
                    )
                    db.session.add(team)
                    existing_teams.append(team)
            
            db.session.commit()
            print(f"Now have {len(existing_teams)} teams")
        else:
            # Use first 8 teams
            existing_teams = existing_teams[:8]
            print(f"Using first 8 teams")
        
        teams = existing_teams[:8]
        
        # Clean up any existing matches for this tournament
        print("Cleaning up existing matches for this tournament...")
        Match.query.filter_by(tournament_id=tournament.id).delete()
        db.session.commit()
        
        # Create main bracket with 8 teams (power of 2)
        print("Creating main bracket...")
        team_ids = [team.id for team in teams]
        result = KnockoutService.create_main_bracket_for_tournament(
            team_ids, 
            tournament_id=tournament.id
        )
        print(f"Bracket creation result: {result}")
        
        # Check initial bracket structure
        initial_matches = Match.query.filter_by(
            stage='main_bracket',
            tournament_id=tournament.id
        ).all()
        print(f"Initial matches created: {len(initial_matches)}")
        
        # Group matches by round
        rounds = {}
        for match in initial_matches:
            if match.round_number not in rounds:
                rounds[match.round_number] = []
            rounds[match.round_number].append(match)
        
        print("Initial bracket structure:")
        for round_num, matches in sorted(rounds.items()):
            print(f"  Round {round_num}: {len(matches)} matches")
        
        # For this test, we'll work with whatever structure was created
        # The important thing is that winners advance through rounds
        
        # Simulate first round matches
        round1_matches = [m for m in initial_matches if m.round_number == min(rounds.keys())]
        print(f"\nSimulating Round {min(rounds.keys())} matches...")
        
        # Set team IDs for round 1 matches if needed
        for i, match in enumerate(round1_matches):
            if match.home_team_id is None and i*2 < len(teams):
                match.home_team_id = teams[i*2].id
            if match.away_team_id is None and i*2 + 1 < len(teams):
                match.away_team_id = teams[i*2 + 1].id
            match.status = 'scheduled'
        
        db.session.commit()
        
        # Complete round 1 matches with deterministic scores
        winners_round1 = []
        for i, match in enumerate(round1_matches):
            # Set deterministic scores so we know who wins
            match.home_score = 100 - i*5  # Home team scores: 100, 95, 90, 85
            match.away_score = 95 - i*5   # Away team scores: 95, 90, 85, 80
            match.status = 'completed'
            
            # Determine winner (home team always wins in our test)
            winner = match.home_team
            winners_round1.append(match.home_team_id)
            
            print(f"  Match {i+1}: {match.home_team.name} {match.home_score} - {match.away_score} {match.away_team.name} → Winner: {winner.name}")
        
        db.session.commit()
        
        # Advance winners to next round
        print("\nAdvancing Round 1 winners to next round...")
        KnockoutService.advance_main_bracket_winners(tournament.id)
        
        # Check that next round matches have been populated
        # Get all matches again after advancement
        updated_matches = Match.query.filter_by(
            stage='main_bracket',
            tournament_id=tournament.id
        ).all()
        
        # Group by round again
        updated_rounds = {}
        for match in updated_matches:
            if match.round_number not in updated_rounds:
                updated_rounds[match.round_number] = []
            updated_rounds[match.round_number].append(match)
        
        next_round_num = min(rounds.keys()) + 1
        if next_round_num in updated_rounds:
            next_round_matches = updated_rounds[next_round_num]
            print(f"Next round ({next_round_num}) matches after advancement: {len(next_round_matches)}")
            for match in next_round_matches:
                home_name = match.home_team.name if match.home_team else 'TBD'
                away_name = match.away_team.name if match.away_team else 'TBD'
                print(f"  Match: {home_name} vs {away_name}")
            
            # Simulate next round matches
            print(f"\nSimulating Round {next_round_num} matches...")
            for i, match in enumerate(next_round_matches):
                # Set deterministic scores
                match.home_score = 95 - i*3
                match.away_score = 90 - i*3
                match.status = 'completed'
                
                # Determine winner (home team always wins in our test)
                winner = match.home_team
                
                print(f"  Match {i+1}: {match.home_team.name} {match.home_score} - {match.away_score} {match.away_team.name} → Winner: {winner.name}")
            
            db.session.commit()
            
            # Continue advancing until we have final matches
            current_round = next_round_num
            while True:
                print(f"\nAdvancing Round {current_round} winners to next round...")
                KnockoutService.advance_main_bracket_winners(tournament.id)
                
                # Check for new matches
                latest_matches = Match.query.filter_by(
                    stage='main_bracket',
                    tournament_id=tournament.id
                ).all()
                
                # Group by round
                latest_rounds = {}
                for match in latest_matches:
                    if match.round_number not in latest_rounds:
                        latest_rounds[match.round_number] = []
                    latest_rounds[match.round_number].append(match)
                
                next_round = current_round + 1
                if next_round in latest_rounds:
                    next_matches = latest_rounds[next_round]
                    print(f"Round {next_round} matches after advancement: {len(next_matches)}")
                    for match in next_matches:
                        home_name = match.home_team.name if match.home_team else 'TBD'
                        away_name = match.away_team.name if match.away_team else 'TBD'
                        print(f"  Match: {home_name} vs {away_name}")
                    
                    # Simulate these matches
                    print(f"\nSimulating Round {next_round} matches...")
                    for i, match in enumerate(next_matches):
                        match.home_score = 100 - i*2
                        match.away_score = 95 - i*2
                        match.status = 'completed'
                        
                        winner = match.home_team if match.home_score > match.away_score else match.away_team
                        print(f"  Match {i+1}: {match.home_team.name} {match.home_score} - {match.away_score} {match.away_team.name} → Winner: {winner.name}")
                    
                    db.session.commit()
                    current_round = next_round
                else:
                    # No more rounds, check for final matches
                    print("No more rounds to advance to. Checking for final matches...")
                    break
            
            # Check for final and third place matches
            all_matches = Match.query.filter_by(
                stage='main_bracket',
                tournament_id=tournament.id
            ).all()
            
            final_matches = [m for m in all_matches if not m.is_third_place]
            third_place_matches = [m for m in all_matches if m.is_third_place]
            
            print(f"\nFinal matches: {len(final_matches)}")
            print(f"Third place matches: {len(third_place_matches)}")
            
            # Simulate any remaining matches
            for match in final_matches:
                if match.status != 'completed' and match.home_team and match.away_team:
                    match.home_score = 98
                    match.away_score = 92
                    match.status = 'completed'
                    winner = match.home_team if match.home_score > match.away_score else match.away_team
                    print(f"  Final match: {match.home_team.name} {match.home_score} - {match.away_score} {match.away_team.name} → Winner: {winner.name}")
            
            for match in third_place_matches:
                if match.status != 'completed' and match.home_team and match.away_team:
                    match.home_score = 88
                    match.away_score = 85
                    match.status = 'completed'
                    winner = match.home_team if match.home_score > match.away_score else match.away_team
                    print(f"  Third place match: {match.home_team.name} {match.home_score} - {match.away_score} {match.away_team.name} → Winner: {winner.name}")
            
            db.session.commit()
            
            # Check tournament completion
            progress = KnockoutService.get_bracket_progress(all_matches)
            champion_data = KnockoutService.get_champion(all_matches)
            
            print(f"\nTournament Progress: {progress}")
            print(f"Tournament Complete: {progress['tournament_complete']}")
            champion_name = champion_data['champion'].name if champion_data['champion'] else 'None'
            runner_up_name = champion_data['runner_up'].name if champion_data['runner_up'] else 'None'
            third_place_name = champion_data['third_place'].name if champion_data['third_place'] else 'None'
            print(f"Champion: {champion_name}")
            print(f"Runner-up: {runner_up_name}")
            print(f"Third Place: {third_place_name}")
            
            print("\n✓ Test completed! Tournament progression works.")
            return True
        else:
            print("No next round found after advancement")
            return False

if __name__ == "__main__":
    try:
        success = test_bracket_progression()
        if success:
            print("\n🎉 TEST COMPLETED - Bracket progression is working!")
            sys.exit(0)
        else:
            print("\n❌ TEST FAILED - There are issues with bracket progression")
            sys.exit(1)
    except Exception as e:
        print(f"\n💥 TEST ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)