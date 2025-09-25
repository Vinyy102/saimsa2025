from typing import List, Dict, Any, Optional
from flask import current_app
from sqlalchemy import text
from app import db
from .models import Sport, Team, Match, Venue

class MultiSportService:
    """Service to handle operations across multiple sport databases in the old multi-database approach.
    
    NOTE: This service is designed for the old multi-database approach using bind keys.
    The application has been refactored to use a single database approach, so this service
    has been adapted to work with the single database by returning the sport code as the bind key.
    """

    @staticmethod
    def get_all_sports() -> List[Sport]:
        return Sport.query.order_by(Sport.name.asc()).all()

    @staticmethod
    def get_bind_keys_for_sport_code(sport_code: str) -> List[str]:
        """Get bind keys for a sport code.
        
        In the single database approach, we return the sport code itself as the bind key.
        """
        sport: Optional[Sport] = Sport.query.filter_by(code=sport_code).first()
        if not sport:
            return []
        # In the single database approach, we use the sport code as the bind key
        return [sport.code]

    @staticmethod
    def _query_all_binds(model, binds: List[str]) -> List[Any]:
        """Query all records from the specified model.
        
        In the single database approach, we simply query all records from the model
        since there's only one database.
        """
        # In the single database approach, we don't need to switch binds
        return model.query.all()

    @classmethod
    def get_all_teams(cls) -> List[Team]:
        """Get all teams from all sports."""
        return Team.query.all()

    @classmethod
    def get_all_teams_with_bind(cls) -> List[Dict[str, Any]]:
        """Get all teams with their associated sport information."""
        annotated: List[Dict[str, Any]] = []
        teams = Team.query.all()
        for team in teams:
            annotated.append({
                'team': team,
                'bind_key': team.sport.code if team.sport else None,
                'sport_code': team.sport.code if team.sport else None,
                'sport_name': team.sport.name if team.sport else None
            })
        return annotated

    @classmethod
    def get_all_matches(cls) -> List[Match]:
        """Get all matches from all sports."""
        return Match.query.all()

    @classmethod
    def get_all_venues(cls) -> List[Venue]:
        """Get all venues from all sports."""
        return Venue.query.all()

    @classmethod
    def get_teams_for_sport(cls, sport_code: str) -> List[Team]:
        """Get teams for a specific sport."""
        sport = Sport.query.filter_by(code=sport_code).first()
        if not sport:
            return []
        return Team.query.filter_by(sport_id=sport.id).all()

    @classmethod
    def get_matches_for_sport(cls, sport_code: str) -> List[Match]:
        """Get matches for a specific sport."""
        sport = Sport.query.filter_by(code=sport_code).first()
        if not sport:
            return []
        teams = Team.query.filter_by(sport_id=sport.id).all()
        team_ids = [team.id for team in teams]
        return Match.query.filter(
            (Match.home_team_id.in_(team_ids)) | (Match.away_team_id.in_(team_ids))
        ).all()

    @classmethod
    def get_venues_for_sport(cls, sport_code: str) -> List[Venue]:
        """Get venues for a specific sport."""
        sport = Sport.query.filter_by(code=sport_code).first()
        if not sport:
            return []
        return Venue.query.filter_by(sport_id=sport.id).all()

    @staticmethod
    def _all_sport_binds() -> List[str]:
        """Get all sport codes as bind keys (single database approach)."""
        sports = Sport.query.all()
        return [sport.code for sport in sports]

    @classmethod
    def count_team_name_across_binds(cls, name: str) -> int:
        """Count team name occurrences across all sports."""
        # In single database approach, we just count teams with the given name
        return Team.query.filter_by(name=name).count()

    @classmethod
    def delete_team_name_across_binds(cls, name: str) -> int:
        """Delete teams with the given name across all sports."""
        # In single database approach, we just delete teams with the given name
        teams = Team.query.filter_by(name=name).all()
        count = len(teams)
        for team in teams:
            db.session.delete(team)
        db.session.commit()
        return count