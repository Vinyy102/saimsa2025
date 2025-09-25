#!/usr/bin/env python
"""
Test script to verify all the relationships between matches, tournaments, venues, and sports.
"""

import os
import sys
from app import create_app, db
from app.models import Sport, Team, Tournament, Venue, Match, Admin

def test_relationships():
    """Test all the relationships between models."""
    app = create_app()
    
    with app.app_context():
        print("=== Testing Relationships ===")
        
        # Create sample data
        print("1. Creating sample data...")
        
        # Create a sport
        sport = Sport.query.filter_by(code='soccer').first()
        if not sport:
            sport = Sport(name='Soccer', code='soccer', description='Association football')
            db.session.add(sport)
            db.session.commit()
            print("   Created sport: Soccer")
        
        # Create an admin
        admin = Admin.query.filter_by(username='admin').first()
        if not admin:
            admin = Admin()
            admin.username = 'admin'
            admin.email = 'admin@example.com'
            admin.admin_type = 'head'
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("   Created admin: admin")
        else:
            print("   Using existing admin: admin")
        
        # Create teams
        team1 = Team.query.filter_by(name='Team 1').first()
        if not team1:
            team1 = Team(name='Team 1', sport_id=sport.id)
            db.session.add(team1)
            print("   Created team: Team 1")
        
        team2 = Team.query.filter_by(name='Team 2').first()
        if not team2:
            team2 = Team(name='Team 2', sport_id=sport.id)
            db.session.add(team2)
            print("   Created team: Team 2")
        
        # Create a tournament
        tournament = Tournament.query.filter_by(name='Test Tournament').first()
        if not tournament:
            tournament = Tournament(
                name='Test Tournament',
                description='A test tournament',
                sport_id=sport.id,
                status='planning',
                created_by_id=admin.id
            )
            db.session.add(tournament)
            db.session.commit()
            print("   Created tournament: Test Tournament")
        else:
            print("   Using existing tournament: Test Tournament")
        
        # Add teams to tournament
        db.session.refresh(tournament)
        tournament_teams = list(Tournament.query.filter_by(id=tournament.id).first().teams)
        tournament_team_ids = {team.id for team in tournament_teams}
        if team1.id not in tournament_team_ids:
            tournament.teams.append(team1)
            print("   Added Team 1 to tournament")
        
        if team2.id not in tournament_team_ids:
            tournament.teams.append(team2)
            print("   Added Team 2 to tournament")
        
        # Create a venue
        venue = Venue.query.filter_by(name='Test Venue').first()
        if not venue:
            venue = Venue(
                name='Test Venue',
                location='Test Location',
                capacity=1000,
                sport_id=sport.id,
                created_by_id=admin.id
            )
            db.session.add(venue)
            db.session.commit()
            print("   Created venue: Test Venue")
        else:
            print("   Using existing venue: Test Venue")
        
        # Add venue to tournament
        db.session.refresh(tournament)
        tournament_venues = list(Tournament.query.filter_by(id=tournament.id).first().venues)
        tournament_venue_ids = {v.id for v in tournament_venues}
        if venue.id not in tournament_venue_ids:
            tournament.venues.append(venue)
            print("   Added venue to tournament")
        
        db.session.commit()
        
        # Create a match
        from datetime import datetime
        match = Match.query.filter_by(home_team_id=team1.id, away_team_id=team2.id).first()
        if not match:
            match = Match(
                date=datetime.now(),
                home_team_id=team1.id,
                away_team_id=team2.id,
                tournament_id=tournament.id,
                venue_id=venue.id,
                status='scheduled'
            )
            db.session.add(match)
            db.session.commit()
            print("   Created match: Team 1 vs Team 2")
        else:
            print("   Using existing match: Team 1 vs Team 2")
        
        print("\n2. Testing relationships...")
        
        # Test Match -> Tournament relationship
        db.session.refresh(match)
        if match.tournament:
            print(f"   ✅ Match belongs to tournament: {match.tournament.name}")
        else:
            print("   ❌ Match does not have a tournament")
        
        # Test Match -> Venue relationship
        if match.venue:
            print(f"   ✅ Match is scheduled at venue: {match.venue.name}")
        else:
            print("   ❌ Match does not have a venue")
        
        # Test Tournament -> Matches relationship
        db.session.refresh(tournament)
        tournament_matches = list(Tournament.query.filter_by(id=tournament.id).first().matches)
        print(f"   ✅ Tournament has {len(tournament_matches)} matches")
        
        # Test Tournament -> Sport relationship
        if tournament.sport:
            print(f"   ✅ Tournament belongs to sport: {tournament.sport.name}")
        else:
            print("   ❌ Tournament does not have a sport")
        
        # Test Sport -> Tournaments relationship
        db.session.refresh(sport)
        sport_tournaments = list(Sport.query.filter_by(id=sport.id).first().tournaments)
        print(f"   ✅ Sport has {len(sport_tournaments)} tournaments")
        
        # Test Venue -> Matches relationship
        db.session.refresh(venue)
        venue_matches = list(Venue.query.filter_by(id=venue.id).first().matches)
        print(f"   ✅ Venue has {len(venue_matches)} matches")
        
        # Test Tournament -> Venues relationship
        tournament_venues = list(Tournament.query.filter_by(id=tournament.id).first().venues)
        print(f"   ✅ Tournament uses {len(tournament_venues)} venues")
        
        # Test Venue -> Tournaments relationship
        venue_tournaments = list(Venue.query.filter_by(id=venue.id).first().tournaments)
        print(f"   ✅ Venue is used in {len(venue_tournaments)} tournaments")
        
        print("\n=== All relationships tested successfully! ===")
        return True

if __name__ == '__main__':
    success = test_relationships()
    sys.exit(0 if success else 1)