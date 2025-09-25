from . import db
from .models import AuditLog
from flask import request
from flask_login import current_user
import json
from datetime import datetime
from typing import Dict, Any, Optional

class AuditService:
    @staticmethod
    def log_action(
        action: str,
        entity_type: str,
        entity_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None,
        user_id: Optional[int] = None,
        ip_address: Optional[str] = None
    ) -> AuditLog:
        """
        Log an action to the audit log.
        
        Args:
            action: The action performed (CREATE, UPDATE, DELETE, etc.)
            entity_type: The type of entity being modified (Team, Match, etc.)
            entity_id: The ID of the entity being modified (optional)
            details: Additional details about the action (optional)
            user_id: The ID of the user performing the action (optional, will use current_user if not provided)
            ip_address: The IP address of the user (optional, will extract from request if not provided)
            
        Returns:
            The created AuditLog object
        """
        try:
            # Get user ID if not provided
            if user_id is None and current_user.is_authenticated:
                user_id = current_user.id
            
            # Get IP address if not provided
            if ip_address is None:
                ip_address = AuditService._get_client_ip()
            
            # Create audit log entry
            audit_log = AuditLog(
                user_id=user_id,
                action=action,
                entity_type=entity_type,
                entity_id=entity_id,
                details=json.dumps(details) if details else None,
                ip_address=ip_address
            )
            
            # Add to database
            db.session.add(audit_log)
            db.session.commit()
            
            return audit_log
        except Exception as e:
            # Rollback the session to clear any failed transactions
            db.session.rollback()
            # Log the error but don't fail the main operation
            print(f"ERROR in audit logging: {str(e)}")
            # Return a dummy audit log object
            return AuditLog()
    
    @staticmethod
    def log_team_creation(team_id: int, team_name: str, coach_name: str, sport_id: int, country_name: Optional[str] = None) -> AuditLog:
        """Log team creation."""
        details = {
            'team_name': team_name,
            'coach_name': coach_name,
            'sport_id': sport_id,
            'country_name': country_name
        }
        return AuditService.log_action(
            action='CREATE',
            entity_type='Team',
            entity_id=team_id,
            details=details
        )
    
    @staticmethod
    def log_team_update(team_id: int, old_data: Dict[str, Any], new_data: Dict[str, Any]) -> AuditLog:
        """Log team update."""
        details = {
            'old_data': old_data,
            'new_data': new_data
        }
        return AuditService.log_action(
            action='UPDATE',
            entity_type='Team',
            entity_id=team_id,
            details=details
        )
    
    @staticmethod
    def log_team_deletion(team_id: int, team_name: str) -> AuditLog:
        """Log team deletion."""
        details = {
            'team_name': team_name
        }
        return AuditService.log_action(
            action='DELETE',
            entity_type='Team',
            entity_id=team_id,
            details=details
        )
    
    @staticmethod
    def log_match_creation(match_id: int, home_team_id: int, away_team_id: int, date: datetime, location: str) -> AuditLog:
        """Log match creation."""
        details = {
            'home_team_id': home_team_id,
            'away_team_id': away_team_id,
            'date': date.isoformat() if date else None,
            'location': location
        }
        return AuditService.log_action(
            action='CREATE',
            entity_type='Match',
            entity_id=match_id,
            details=details
        )
    
    @staticmethod
    def log_match_update(match_id: int, old_data: Dict[str, Any], new_data: Dict[str, Any]) -> AuditLog:
        """Log match update."""
        details = {
            'old_data': old_data,
            'new_data': new_data
        }
        return AuditService.log_action(
            action='UPDATE',
            entity_type='Match',
            entity_id=match_id,
            details=details
        )
    
    @staticmethod
    def log_match_deletion(match_id: int) -> AuditLog:
        """Log match deletion."""
        return AuditService.log_action(
            action='DELETE',
            entity_type='Match',
            entity_id=match_id
        )
    
    @staticmethod
    def log_match_score_update(match_id: int, old_home_score: int, old_away_score: int, new_home_score: int, new_away_score: int) -> AuditLog:
        """Log match score update."""
        details = {
            'old_home_score': old_home_score,
            'old_away_score': old_away_score,
            'new_home_score': new_home_score,
            'new_away_score': new_away_score
        }
        return AuditService.log_action(
            action='UPDATE_SCORE',
            entity_type='Match',
            entity_id=match_id,
            details=details
        )
    
    @staticmethod
    def log_tournament_creation(tournament_id: int, name: str, sport_id: int) -> AuditLog:
        """Log tournament creation."""
        details = {
            'name': name,
            'sport_id': sport_id
        }
        return AuditService.log_action(
            action='CREATE',
            entity_type='Tournament',
            entity_id=tournament_id,
            details=details
        )
    
    @staticmethod
    def log_tournament_update(tournament_id: int, old_data: Dict[str, Any], new_data: Dict[str, Any]) -> AuditLog:
        """Log tournament update."""
        details = {
            'old_data': old_data,
            'new_data': new_data
        }
        return AuditService.log_action(
            action='UPDATE',
            entity_type='Tournament',
            entity_id=tournament_id,
            details=details
        )
    
    @staticmethod
    def log_tournament_deletion(tournament_id: int, name: str) -> AuditLog:
        """Log tournament deletion."""
        details = {
            'name': name
        }
        return AuditService.log_action(
            action='DELETE',
            entity_type='Tournament',
            entity_id=tournament_id,
            details=details
        )
    
    @staticmethod
    def log_player_addition(player_id: int, player_name: str, team_id: int) -> AuditLog:
        """Log player addition."""
        details = {
            'player_name': player_name,
            'team_id': team_id
        }
        return AuditService.log_action(
            action='CREATE',
            entity_type='Player',
            entity_id=player_id,
            details=details
        )
    
    @staticmethod
    def log_venue_creation(venue_id: int, venue_name: str, location: str, sport_id: int) -> AuditLog:
        """Log venue creation."""
        details = {
            'venue_name': venue_name,
            'location': location,
            'sport_id': sport_id
        }
        return AuditService.log_action(
            action='CREATE',
            entity_type='Venue',
            entity_id=venue_id,
            details=details
        )
    
    @staticmethod
    def log_venue_update(venue_id: int, old_data: Dict[str, Any], new_data: Dict[str, Any]) -> AuditLog:
        """Log venue update."""
        details = {
            'old_data': old_data,
            'new_data': new_data
        }
        return AuditService.log_action(
            action='UPDATE',
            entity_type='Venue',
            entity_id=venue_id,
            details=details
        )
    
    @staticmethod
    def log_venue_deletion(venue_id: int, venue_name: str) -> AuditLog:
        """Log venue deletion."""
        details = {
            'venue_name': venue_name
        }
        return AuditService.log_action(
            action='DELETE',
            entity_type='Venue',
            entity_id=venue_id,
            details=details
        )
    
    @staticmethod
    def log_tournament_finish(tournament_id: int, name: str) -> AuditLog:
        """Log tournament finish."""
        details = {
            'name': name
        }
        return AuditService.log_action(
            action='FINISH',
            entity_type='Tournament',
            entity_id=tournament_id,
            details=details
        )
    
    @staticmethod
    def log_tournament_reset() -> AuditLog:
        """Log tournament reset."""
        return AuditService.log_action(
            action='RESET',
            entity_type='Tournament',
            entity_id=None
        )
    
    @staticmethod
    def log_fixture_clear(clear_type: str, count: int) -> AuditLog:
        """Log fixture clearing."""
        details = {
            'clear_type': clear_type,
            'count': count
        }
        return AuditService.log_action(
            action='CLEAR_FIXTURES',
            entity_type='Match',
            entity_id=None,
            details=details
        )
    
    @staticmethod
    def _get_client_ip() -> str:
        """
        Get the client's IP address from the request.
        
        Returns:
            The client's IP address as a string
        """
        if request:
            # Check if behind a proxy
            x_forwarded_for = request.headers.get('X-Forwarded-For')
            if x_forwarded_for:
                # X-Forwarded-For can contain multiple IPs, get the first one
                return x_forwarded_for.split(',')[0].strip()
            x_real_ip = request.headers.get('X-Real-IP')
            if x_real_ip:
                return x_real_ip
            if request.remote_addr:
                return request.remote_addr
        return 'unknown'