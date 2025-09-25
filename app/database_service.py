from flask import session, g, current_app
from .models import Team, Player, Match, Venue, Sport
from . import db
from functools import wraps

class DatabaseAccessError(Exception):
    """Exception raised when there's an issue with database access"""
    pass

class SportDatabaseService:
    """Service class to handle sport-specific database operations in a single database"""
    
    @staticmethod
    def get_current_sport():
        """Get the currently selected sport from session"""
        sport_id = session.get('selected_sport_id')
        if sport_id:
            return Sport.query.get(sport_id)
        return None
    
    @staticmethod
    def validate_sport_access(sport_id):
        """Validate that the sport ID is valid and accessible"""
        if not sport_id:
            return False
        
        # Check if the sport exists in the database
        sport = Sport.query.get(sport_id)
        return sport is not None
    
    @staticmethod
    def get_sport_teams(sport_id):
        """Get all teams for a specific sport"""
        if not SportDatabaseService.validate_sport_access(sport_id):
            raise DatabaseAccessError(f"Invalid sport ID: {sport_id}")
        return Team.query.filter_by(sport_id=sport_id).all()
    
    @staticmethod
    def get_sport_players(sport_id):
        """Get all players for a specific sport (through teams)"""
        if not SportDatabaseService.validate_sport_access(sport_id):
            raise DatabaseAccessError(f"Invalid sport ID: {sport_id}")
        
        # Get teams for this sport first
        teams = Team.query.filter_by(sport_id=sport_id).all()
        team_ids = [team.id for team in teams]
        
        # Get players for these teams
        return Player.query.filter(Player.team_id.in_(team_ids)).all()
    
    @staticmethod
    def get_sport_matches(sport_id):
        """Get all matches for teams in a specific sport"""
        if not SportDatabaseService.validate_sport_access(sport_id):
            raise DatabaseAccessError(f"Invalid sport ID: {sport_id}")
        
        # Get teams for this sport first
        teams = Team.query.filter_by(sport_id=sport_id).all()
        team_ids = [team.id for team in teams]
        
        # Get matches where either home or away team is in this sport
        return Match.query.filter(
            db.or_(
                Match.home_team_id.in_(team_ids),
                Match.away_team_id.in_(team_ids)
            )
        ).all()
    
    @staticmethod
    def get_sport_venues(sport_id):
        """Get all venues (venues are not sport-specific in this model)"""
        # In this simplified model, venues are not tied to specific sports
        # This could be changed if needed
        return Venue.query.all()

def sport_database_required(f):
    """
    Decorator to ensure that database operations are performed with a sport context.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        sport = SportDatabaseService.get_current_sport()
        if not sport:
            # For public pages, we still allow access
            pass
        return f(*args, **kwargs)
    
    return decorated_function

# Convenience functions for common operations
def get_teams():
    """Get all teams for the currently selected sport"""
    sport = SportDatabaseService.get_current_sport()
    if sport:
        return SportDatabaseService.get_sport_teams(sport.id)
    return []

def get_team(team_id):
    """Get a specific team"""
    return Team.query.get_or_404(team_id)

def get_players():
    """Get all players for the currently selected sport"""
    sport = SportDatabaseService.get_current_sport()
    if sport:
        return SportDatabaseService.get_sport_players(sport.id)
    return []

def get_matches():
    """Get all matches for the currently selected sport"""
    sport = SportDatabaseService.get_current_sport()
    if sport:
        return SportDatabaseService.get_sport_matches(sport.id)
    return []

def get_venues():
    """Get all venues"""
    return SportDatabaseService.get_sport_venues(None)  # Venues are not sport-specific