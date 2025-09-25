from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from . import db
from .models import Tournament, Team, Sport, Match, Venue
from .group_stage_service import GroupStageService
from .match_service import MatchService
from .scheduling_service import SchedulingService
import random


class TournamentService:
    # Define excluded sports that should never generate tournaments
    EXCLUDED_SPORTS = [
        '10km_road_running', '21km_road_running', 'aerobathon', '5km_fun_walk',
        'tug_of_war', 'athletics_100m_(m)', 'athletics_100m(f)', 'hiking',
        'relay', 'fishing', 'golf', 'cycling'
    ]
    
    @staticmethod
    def generate_tournament_for_sport(sport_id: int, team_ids: List[int], venue_ids: Optional[List[int]] = None, start_date=None, created_by_id=None) -> Dict[str, Any]:
        """
        Generate a tournament for a specific sport with only teams from that sport.
        
        Args:
            sport_id: ID of the sport for which to create the tournament
            team_ids: List of team IDs to include (must all be from the same sport)
            venue_ids: List of venue IDs to use for scheduling (optional)
            start_date: Start date for tournament (optional - ignored)
            created_by_id: ID of the admin creating the tournament (optional)
            
        Returns:
            Dictionary with information about created tournament
        """
        if venue_ids is None:
            venue_ids = []
        
        # Get the sport
        sport = Sport.query.get(sport_id)
        if not sport:
            return {
                'success': False,
                'error': 'Invalid sport ID'
            }
        
        # Check if the sport is in the excluded list
        if sport.code in TournamentService.EXCLUDED_SPORTS:
            return {
                'success': False,
                'error': f'Tournaments cannot be generated for {sport.name}'
            }
        
        # Validate that all teams belong to the specified sport
        teams = Team.query.filter(Team.id.in_(team_ids), Team.sport_id == sport_id).all()
        if len(teams) != len(team_ids):
            return {
                'success': False,
                'error': 'Some teams do not belong to the selected sport'
            }
        
        if len(teams) < 2:
            return {
                'success': False,
                'error': 'At least 2 teams are required for a tournament'
            }
        
        # Check for existing tournament for this sport that is not finished or deleted
        existing_tournament = Tournament.query.filter(
            Tournament.sport_id == sport_id,
            Tournament.is_finished == False,
            Tournament.is_deleted == False,
            Tournament.status != 'cancelled',
            Tournament.status != 'completed'
        ).first()
        if existing_tournament:
            return {
                'success': False,
                'error': f'A tournament already exists for {sport.name}. Please finish or delete the existing tournament before creating a new one.'
            }
        
        # Create the tournament without date information
        tournament = Tournament(
            name=f"{sport.name} Tournament",
            description=f"Tournament for {sport.name}",
            sport_id=sport_id,
            start_date=datetime.now(),  # Provide default date
            end_date=datetime.now() + timedelta(days=30),  # Provide default end date
            status='ongoing',
            created_by_id=created_by_id or 1
        )
        db.session.add(tournament)
        db.session.flush()
        
        # Add teams to tournament
        for team in teams:
            tournament.teams.append(team)
        
        try:
            # Filter venues to only those belonging to this sport
            sport_venue_ids = []
            if venue_ids:
                sport_venue_ids = [venue.id for venue in Venue.query.filter(Venue.id.in_(venue_ids)).all() if venue.sport_id == sport_id]
            
            # Generate fixtures and capture created matches
            created_match_ids = []
            if len(teams) >= 6:
                # Get the sport code for specific sports handling
                sport_code = sport.code if hasattr(sport, 'code') else sport.name.lower()
                result = GroupStageService.generate_group_stage(
                    team_ids=team_ids,
                    venue_ids=sport_venue_ids,
                    sport_code=sport_code,
                    tournament_id=tournament.id
                )
                fixtures_created = result['fixtures_created']
                # Attempt to get match IDs if available
                if 'match_ids' in result:
                    created_match_ids = result['match_ids']
            else:
                # If round robin returns match IDs, use them
                round_robin_result = MatchService.generate_round_robin_fixtures(
                    team_ids=team_ids,
                    venue_ids=sport_venue_ids,
                    clear_only_sport_matches=True
                )
                if isinstance(round_robin_result, dict) and 'match_ids' in round_robin_result:
                    fixtures_created = round_robin_result.get('fixtures_created', 0)
                    created_match_ids = round_robin_result['match_ids']
                else:
                    fixtures_created = round_robin_result
            
            # Associate only newly created matches with tournament
            if created_match_ids:
                matches = Match.query.filter(Match.id.in_(created_match_ids)).all()
                for match in matches:
                    match.tournament_id = tournament.id
                db.session.commit()
            else:
                # Fallback: previous logic (less safe)
                sport_team_ids = [team.id for team in teams]
                matches = Match.query.filter(
                    Match.tournament_id.is_(None),
                    db.and_(
                        Match.home_team_id.in_(sport_team_ids),
                        Match.away_team_id.in_(sport_team_ids)
                    )
                ).all()
                for match in matches:
                    match.tournament_id = tournament.id
                db.session.commit()
            
            return {
                'success': True,
                'tournament': tournament,
                'sport': sport,
                'teams_count': len(teams),
                'fixtures_created': fixtures_created
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': f'Error generating fixtures: {str(e)}'
            }
    
    @staticmethod
    def generate_tournaments_for_sports(team_ids: List[int], venue_ids: Optional[List[int]] = None, start_date=None, created_by_id=None) -> Dict[str, Any]:
        """
        Generate separate tournaments for each sport with their associated teams.
        Prevents duplicate tournaments by checking for existing ones first.
        
        Args:
            team_ids: List of team IDs to include in tournaments
            venue_ids: List of venue IDs to use for scheduling (optional)
            start_date: Start date for tournaments (optional - ignored)
            created_by_id: ID of the admin creating the tournament (optional)
            
        Returns:
            Dictionary with information about created tournaments
        """
        if venue_ids is None:
            venue_ids = []
        
        # Get all teams with their sport information - strict filtering to ensure teams belong to their sport
        teams = Team.query.filter(Team.id.in_(team_ids)).all()
        
        # Filter out teams from excluded sports
        valid_teams = [team for team in teams if team.sport.code not in TournamentService.EXCLUDED_SPORTS]
        
        # If no valid teams remain, return early
        if not valid_teams:
            return {
                'tournaments_created': 0,
                'total_fixtures': 0,
                'tournaments': [],
                'message': 'No valid teams found. All selected teams are from sports that do not support tournament generation.'
            }
        
        # Create a dictionary to organize teams by sport, but only include teams that actually belong to that sport
        teams_by_sport = {}
        for team in valid_teams:
            # Double-check that the team actually belongs to its sport
            if team.sport_id and team.sport:
                # Verify the team's sport_id matches the sport it's associated with
                if team.sport.id == team.sport_id:
                    if team.sport_id not in teams_by_sport:
                        teams_by_sport[team.sport_id] = {
                            'sport': team.sport,
                            'teams': []
                        }
                    teams_by_sport[team.sport_id]['teams'].append(team)
                else:
                    # Log teams that don't belong to their sport for debugging
                    print(f"Warning: Team {team.name} (ID: {team.id}) has sport_id {team.sport_id} but is associated with sport {team.sport.name} (ID: {team.sport.id})")
        
        # Get all venues if venue_ids were provided
        all_venues = []
        if venue_ids:
            all_venues = Venue.query.filter(Venue.id.in_(venue_ids)).all()
        
        # Create tournaments for each sport
        created_tournaments = []
        total_fixtures = 0
        
        for sport_id, sport_data in teams_by_sport.items():
            # Strictly filter teams for this sport only - double check they belong to this sport
            sport_teams = [team for team in sport_data['teams'] if team.sport_id == sport_id]
            
            # Only proceed if we have at least 2 teams for this sport
            if len(sport_teams) >= 2:
                # Check if a tournament already exists for this sport that is not finished or deleted
                existing_tournament = Tournament.query.filter(
                    Tournament.sport_id == sport_id,
                    Tournament.is_finished == False,
                    Tournament.is_deleted == False,
                    Tournament.status != 'cancelled',
                    Tournament.status != 'completed'
                ).first()
                
                if existing_tournament:
                    # Skip creating tournament for this sport
                    continue
                
                # Create tournament for this sport without date information
                tournament = Tournament(
                    name=f"{sport_data['sport'].name} Tournament",
                    description=f"Tournament for {sport_data['sport'].name}",
                    sport_id=sport_id,
                    start_date=datetime.now(),  # Provide default date
                    end_date=datetime.now() + timedelta(days=30),  # Provide default end date
                    status='ongoing',
                    created_by_id=created_by_id or 1
                )
                db.session.add(tournament)
                db.session.flush()
                
                # Ensure we only use team IDs that actually belong to this sport
                sport_team_ids = [team.id for team in sport_teams if team.sport_id == sport_id]
                
                # Add teams to tournament
                for team in sport_teams:
                    # Double-check the team belongs to this sport before adding
                    if team.sport_id == sport_id:
                        tournament.teams.append(team)
                
                try:
                    # Filter venues to only those belonging to this sport
                    # Use the many-to-many relationship between venues and sports
                    sport_venue_ids = []
                    if all_venues:
                        sport_venue_ids = [venue.id for venue in all_venues if any(sport.id == sport_id for sport in venue.sports)]
                    
                    # Generate fixtures and capture created matches
                    created_match_ids = []
                    if len(sport_teams) >= 6:
                        # Get the sport code for specific sports handling
                        sport_code = sport_data['sport'].code if hasattr(sport_data['sport'], 'code') else sport_data['sport'].name.lower()
                        result = GroupStageService.generate_group_stage(
                            team_ids=sport_team_ids,
                            venue_ids=sport_venue_ids,
                            sport_code=sport_code,
                            tournament_id=tournament.id
                        )
                        fixtures_created = result['fixtures_created']
                        if 'match_ids' in result:
                            created_match_ids = result['match_ids']
                    else:
                        round_robin_result = MatchService.generate_round_robin_fixtures(
                            team_ids=sport_team_ids,
                            venue_ids=sport_venue_ids,
                            clear_only_sport_matches=True
                        )
                        if isinstance(round_robin_result, dict) and 'match_ids' in round_robin_result:
                            fixtures_created = round_robin_result.get('fixtures_created', 0)
                            created_match_ids = round_robin_result['match_ids']
                        else:
                            fixtures_created = round_robin_result
                    
                    total_fixtures += fixtures_created
                    
                    # Associate only newly created matches with tournament
                    if created_match_ids:
                        matches = Match.query.filter(Match.id.in_(created_match_ids)).all()
                        for match in matches:
                            match.tournament_id = tournament.id
                        db.session.commit()
                    else:
                        # Fallback: previous logic (less safe)
                        matches = Match.query.filter(
                            Match.tournament_id.is_(None),
                            db.and_(
                                Match.home_team_id.in_(sport_team_ids),
                                Match.away_team_id.in_(sport_team_ids)
                            )
                        ).all()
                        for match in matches:
                            match.tournament_id = tournament.id
                        db.session.commit()
                    
                    created_tournaments.append({
                        'tournament': tournament,
                        'sport': sport_data['sport'],
                        'teams_count': len(sport_teams),
                        'fixtures_created': fixtures_created
                    })
                    
                except Exception as e:
                    db.session.rollback()
                    continue
        
        message = None
        if len(valid_teams) < len(teams):
            excluded_teams = [team for team in teams if team.sport.code in TournamentService.EXCLUDED_SPORTS]
            excluded_sport_names = list(set([team.sport.name for team in excluded_teams]))
            message = f'Some teams were excluded as they belong to sports that do not support tournament generation: {", ".join(excluded_sport_names)}. Generated tournaments for remaining teams only.'
        
        return {
            'tournaments_created': len(created_tournaments),
            'total_fixtures': total_fixtures,
            'tournaments': created_tournaments,
            'message': message
        }
    
    @staticmethod
    def get_tournaments_with_matches() -> Dict[str, Any]:
        """
        Get all tournaments with their associated matches, grouped by tournament.
        
        Returns:
            Dictionary with tournaments and their matches
        """
        try:
            # Get all tournaments that are not cancelled
            tournaments = Tournament.query.filter(
                Tournament.status != 'cancelled'
            ).all()
            
            # Create a dictionary to hold tournaments with their matches
            tournaments_data = {}
            
            for tournament in tournaments:
                # Get all matches for this tournament with venue information
                matches = Match.query.options(db.joinedload(Match.venue)).filter_by(tournament_id=tournament.id).order_by(Match.date).all()
                
                # Group matches by group and match day for display
                group_matches = {}
                for match in matches:
                    # Use group_name if available, otherwise create a default grouping
                    group_name = match.group_name if match.group_name else "Tournament Matches"
                    match_day = match.match_day if match.match_day else "Match Day 1"
                    
                    if group_name not in group_matches:
                        group_matches[group_name] = {}
                    
                    if match_day not in group_matches[group_name]:
                        group_matches[group_name][match_day] = []
                    
                    group_matches[group_name][match_day].append(match)
                
                # Get all teams for this tournament's sport
                all_teams = Team.query.filter_by(sport_id=tournament.sport_id).all()
                
                tournaments_data[tournament.id] = {
                    'tournament': tournament,
                    'matches': matches,
                    'group_matches': group_matches,
                    'all_teams': all_teams
                }
            
            return tournaments_data
        except Exception as e:
            # Rollback the session to clear any failed transactions
            db.session.rollback()
            # Re-raise the exception to be handled by the calling function
            raise e
    
    @staticmethod
    def clear_all_tournaments_and_matches():
        """
        Completely clear all tournaments and matches from the database.
        Correct order: matches → tournament_teams → tournaments
        """
        try:
            # Count before deletion for reporting
            total_tournaments = Tournament.query.count()
            total_matches = Match.query.count()
            group_matches = Match.query.filter_by(stage='group').count()
            knockout_matches = Match.query.filter_by(stage='knockout').count()
            completed_matches = Match.query.filter_by(status='completed').count()
            scheduled_matches = Match.query.filter_by(status='scheduled').count()
            
            # DELETE IN CORRECT ORDER:
            # 1. Delete matches first (they depend on tournaments)
            deleted_matches = Match.query.delete()
            db.session.flush()
            
            # 2. DELETE TEAMS FROM TOURNAMENTS FIRST (this was the missing step!)
            # Clear the tournament_teams association table
            db.session.execute("DELETE FROM tournament_teams")
            db.session.flush()
            
            # 3. Now delete all tournaments
            deleted_tournaments = Tournament.query.delete()
            
            db.session.commit()
            
            return {
                'tournaments_deleted': deleted_tournaments,
                'matches_deleted': deleted_matches,
                'total_tournaments': total_tournaments,
                'total_matches': total_matches,
                'group_matches': group_matches,
                'knockout_matches': knockout_matches,
                'completed_matches': completed_matches,
                'scheduled_matches': scheduled_matches
            }
            
        except Exception as e:
            db.session.rollback()
            raise e
    
    @staticmethod
    def emergency_fix_tournament_606():
        """
        Emergency fix specifically for tournament 606 foreign key issue.
        Run this once, then use the normal reset function.
        """
        try:
            print("Running emergency fix for tournament 606...")
            
            # 1. Check what's blocking deletion
            result = db.session.execute("""
                SELECT tt.tournament_id, tt.team_id, t.name as team_name
                FROM tournament_teams tt
                LEFT JOIN teams t ON tt.team_id = t.id
                WHERE tt.tournament_id = 606
            """)
            blocking_records = result.fetchall()
            
            print(f"Found {len(blocking_records)} blocking records for tournament 606:")
            for record in blocking_records:
                print(f"  Tournament {record[0]}, Team {record[1]} ({record[2]})")
            
            # 2. Delete the specific problematic associations
            if blocking_records:
                deleted_count = db.session.execute(
                    "DELETE FROM tournament_teams WHERE tournament_id = 606"
                ).rowcount
                print(f"Deleted {deleted_count} associations for tournament 606")
            
            # 3. Verify cleanup
            result = db.session.execute(
                "SELECT COUNT(*) FROM tournament_teams WHERE tournament_id = 606"
            )
            remaining = result.scalar()
            print(f"Remaining associations for tournament 606: {remaining}")
            
            db.session.commit()
            
            if remaining == 0:
                print("✅ Emergency fix completed successfully!")
                return True
            else:
                print("❌ Emergency fix failed - associations still exist")
                return False
                
        except Exception as e:
            db.session.rollback()
            print(f"Error during emergency fix: {e}")
            return False
