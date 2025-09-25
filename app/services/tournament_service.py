from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from app import db
from app.models import Tournament, Team, Sport, Match, Venue
from ..group_stage_service import GroupStageService
from ..match_service import MatchService
from ..scheduling_service import SchedulingService
import random


class TournamentService:
    # Define excluded sports that should never generate tournaments
    EXCLUDED_SPORTS = [
        '10km_road_running', '21km_road_running', 'aerobathon', '5km_fun_walk',
        'tug_of_war', 'athletics_100m_(m)', 'athletics_100m(f)', 'hiking',
        'relay', 'fishing', 'golf', 'cycling'
    ]
    
    @staticmethod
    def _serialize_tournament(tournament):
        """Serialize a Tournament object to a dictionary."""
        return {
            'id': tournament.id,
            'name': tournament.name,
            'description': tournament.description,
            'sport_id': tournament.sport_id,
            'start_date': tournament.start_date.isoformat() if tournament.start_date else None,
            'end_date': tournament.end_date.isoformat() if tournament.end_date else None,
            'registration_deadline': tournament.registration_deadline.isoformat() if tournament.registration_deadline else None,
            'status': tournament.status,
            'max_teams': tournament.max_teams,
            'min_teams': tournament.min_teams,
            'group_stage_enabled': tournament.group_stage_enabled,
            'knockout_stage_enabled': tournament.knockout_stage_enabled,
            'third_place_match': tournament.third_place_match,
            'is_finished': tournament.is_finished,
            'is_deleted': tournament.is_deleted,
            'created_at': tournament.created_at.isoformat() if tournament.created_at else None,
            'created_by_id': tournament.created_by_id,
            'sport': {
                'id': tournament.sport.id if tournament.sport else None,
                'name': tournament.sport.name if tournament.sport else None,
                'code': tournament.sport.code if tournament.sport else None,
                'description': tournament.sport.description if tournament.sport else None,
                'created_at': tournament.sport.created_at.isoformat() if tournament.sport and tournament.sport.created_at else None
            } if tournament.sport else None,
            'teams': [
                {
                    'id': team.id,
                    'name': team.name,
                    'coach': team.coach,
                    'sport_id': team.sport_id,
                    'country': team.country,
                    'municipality': team.municipality,
                    'created_at': team.created_at.isoformat() if team.created_at else None
                }
                for team in tournament.teams
            ]
        }
    
    @staticmethod
    def _serialize_match(match):
        """Serialize a Match object to a dictionary."""
        return {
            'id': match.id,
            'match_id': match.match_id,
            'date': match.date.isoformat() if match.date else None,
            'location': match.location,
            'home_team_id': match.home_team_id,
            'away_team_id': match.away_team_id,
            'home_score': match.home_score,
            'away_score': match.away_score,
            'status': match.status,
            'stage': match.stage,
            'group_name': match.group_name,
            'round_number': match.round_number,
            'match_day': match.match_day,
            'is_knockout': match.is_knockout,
            'bracket_position': match.bracket_position,
            'is_third_place': match.is_third_place,
            'venue_id': match.venue_id,
            'tournament_id': match.tournament_id,
            'venue_specific_match_number': match.venue_specific_match_number,
            'home_team': {
                'id': match.home_team.id,
                'name': match.home_team.name,
                'coach': match.home_team.coach,
                'sport_id': match.home_team.sport_id,
                'country': match.home_team.country,
                'municipality': match.home_team.municipality,
                'created_at': match.home_team.created_at.isoformat() if match.home_team.created_at else None
            } if match.home_team else None,
            'away_team': {
                'id': match.away_team.id,
                'name': match.away_team.name,
                'coach': match.away_team.coach,
                'sport_id': match.away_team.sport_id,
                'country': match.away_team.country,
                'municipality': match.away_team.municipality,
                'created_at': match.away_team.created_at.isoformat() if match.away_team.created_at else None
            } if match.away_team else None,
            'venue': {
                'id': match.venue.id,
                'name': match.venue.name,
                'location': match.venue.location,
                'capacity': match.venue.capacity,
                'is_active': match.venue.is_active,
                'created_at': match.venue.created_at.isoformat() if match.venue.created_at else None,
                'created_by_id': match.venue.created_by_id
            } if match.venue else None
        }
    
    @staticmethod
    def _serialize_team(team):
        """Serialize a Team object to a dictionary."""
        return {
            'id': team.id,
            'name': team.name,
            'coach': team.coach,
            'sport_id': team.sport_id,
            'country': team.country,
            'municipality': team.municipality,
            'created_at': team.created_at.isoformat() if team.created_at else None
        }
    
    @staticmethod
    def _serialize_group_matches(group_matches):
        """Serialize group matches data to a dictionary."""
        serialized_group_matches = {}
        for group_name, match_days in group_matches.items():
            serialized_group_matches[group_name] = {}
            for match_day, matches in match_days.items():
                serialized_group_matches[group_name][match_day] = [
                    TournamentService._serialize_match(match) for match in matches
                ]
        return serialized_group_matches
    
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
        tournament = Tournament()
        tournament.name = f"{sport.name} Tournament"
        tournament.description = f"Tournament for {sport.name}"
        tournament.sport_id = sport_id
        tournament.start_date = datetime.now()  # Provide default date
        tournament.end_date = datetime.now() + timedelta(days=30)  # Provide default end date
        tournament.status = 'ongoing'
        tournament.created_by_id = created_by_id or 1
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
                tournament = Tournament()
                tournament.name = f"{sport_data['sport'].name} Tournament"
                tournament.description = f"Tournament for {sport_data['sport'].name}"
                tournament.sport_id = sport_id
                tournament.start_date = datetime.now()  # Provide default date
                tournament.end_date = datetime.now() + timedelta(days=30)  # Provide default end date
                tournament.status = 'ongoing'
                tournament.created_by_id = created_by_id or 1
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
                    'tournament': TournamentService._serialize_tournament(tournament),
                    'matches': [TournamentService._serialize_match(match) for match in matches],
                    'group_matches': TournamentService._serialize_group_matches(group_matches),
                    'all_teams': [TournamentService._serialize_team(team) for team in all_teams]
                }
            
            return tournaments_data
        except Exception as e:
            # Rollback the session to clear any failed transactions
            db.session.rollback()
            # Re-raise the exception to be handled by the calling function
            raise e
    
    @staticmethod
    def clear_all_tournaments_and_matches() -> Dict[str, int]:
        """
        Clear all tournaments and matches with improved deadlock handling
        """
        import time
        import random
        
        max_retries = 5
        for attempt in range(max_retries):
            try:
                # Import the necessary models and association table
                from ..models import Match, Tournament, tournament_teams
                
                # Count items before deletion for reporting
                matches_deleted = Match.query.count()
                tournaments_deleted = Tournament.query.count()

                # 1. Delete all matches. This resolves foreign key constraints from matches to tournaments.
                db.session.query(Match).delete(synchronize_session=False)

                # 2. Explicitly delete all entries from the tournament_teams association table.
                # This is the key fix for the ForeignKeyViolation.
                db.session.execute(tournament_teams.delete())

                # 3. Now, delete all tournaments.
                db.session.query(Tournament).delete(synchronize_session=False)

                # Commit the transaction
                db.session.commit()

                return {
                    'matches_deleted': matches_deleted,
                    'tournaments_deleted': tournaments_deleted,
                    'total_deleted': matches_deleted + tournaments_deleted
                }
                
            except Exception as e:
                db.session.rollback()
                # If it's a deadlock and we have more retries, wait and try again
                if 'deadlock detected' in str(e).lower() and attempt < max_retries - 1:
                    # Wait a random amount of time before retrying (exponential backoff)
                    wait_time = 0.1 * (2 ** attempt) + random.uniform(0, 0.1)
                    time.sleep(wait_time)
                    continue
                else:
                    # Re-raise the exception if it's not a deadlock or we've exhausted retries
                    raise e
        
        # This should never be reached, but just in case
        raise Exception("Failed to clear tournaments and matches after multiple attempts")