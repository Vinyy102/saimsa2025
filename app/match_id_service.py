from . import db
from .models import Match, Tournament, Sport
from datetime import datetime
from typing import List

class MatchIdService:
    @staticmethod
    def assign_sequential_match_ids():
        """
        Assign sequential match IDs to all matches based on their scheduled date.
        The earliest match gets ID continuing from the highest existing ID, the next earliest gets ID + 1, and so on.
        """
        # Get all matches ordered by date
        matches = Match.query.order_by(Match.date).all()
        
        # Find the maximum existing match_id to continue from
        max_existing_id = db.session.query(db.func.max(Match.match_id)).scalar() or 0
        
        # Assign sequential IDs starting from max_existing_id + 1
        for index, match in enumerate(matches, start=max_existing_id + 1):
            match.match_id = index
        
        # Commit changes to database
        db.session.commit()
        
        return len(matches)
    
    @staticmethod
    def assign_sequential_match_ids_newest_first():
        """
        Assign sequential match IDs to all matches based on their scheduled date.
        The newest match gets ID continuing from the highest existing ID, the next newest gets ID + 1, and so on.
        """
        # Get all matches ordered by date descending (newest first)
        matches = Match.query.order_by(Match.date.desc()).all()
        
        # Find the maximum existing match_id to continue from
        max_existing_id = db.session.query(db.func.max(Match.match_id)).scalar() or 0
        
        # Assign sequential IDs starting from max_existing_id + 1
        for index, match in enumerate(matches, start=max_existing_id + 1):
            match.match_id = index
        
        # Commit changes to database
        db.session.commit()
        
        return len(matches)
    
    @staticmethod
    def assign_global_sequential_match_ids():
        """
        Assign sequential match IDs globally across all tournaments based on match date.
        Each match gets a unique ID across the entire system, continuing from the highest existing ID.
        """
        # Get all matches ordered by date across all tournaments
        matches = Match.query.order_by(Match.date).all()
        
        # Find the maximum existing match_id to continue from
        max_existing_id = db.session.query(db.func.max(Match.match_id)).scalar() or 0
        
        # Assign sequential IDs starting from max_existing_id + 1 across all matches
        for index, match in enumerate(matches, start=max_existing_id + 1):
            match.match_id = index
        
        # Commit changes to database
        db.session.commit()
        
        return len(matches)
    
    @staticmethod
    def get_matches_with_sequential_ids():
        """
        Get all matches ordered by their sequential match ID.
        """
        return Match.query.filter(Match.match_id.isnot(None)).order_by(Match.match_id).all()
    
    @staticmethod
    def get_match_by_sequential_id(match_id: int):
        """
        Get a match by its sequential match ID.
        """
        return Match.query.filter_by(match_id=match_id).first()
    
    @staticmethod
    def update_match_sequential_ids():
        """
        Update sequential match IDs for all matches. This should be called whenever
        matches are added or their dates are changed.
        """
        return MatchIdService.assign_global_sequential_match_ids()
    
    @staticmethod
    def assign_venue_specific_match_numbers():
        """
        Assign venue-specific match numbers to all matches.
        Each venue will have matches numbered from 1 to N, ordered by date.
        """
        # Get all matches with venue information, ordered by venue and date
        matches = Match.query.filter(Match.venue_id.isnot(None)).order_by(Match.venue_id, Match.date).all()
        
        # Track match numbers per venue
        venue_match_counts = {}
        
        # Assign venue-specific match numbers and store in database
        for match in matches:
            if match.venue_id not in venue_match_counts:
                venue_match_counts[match.venue_id] = 1
            else:
                venue_match_counts[match.venue_id] += 1
            
            # Store the venue-specific number in the database column
            match.venue_specific_match_number = venue_match_counts[match.venue_id]
        
        # Commit changes to database
        db.session.commit()
        
        return sum(venue_match_counts.values())
    
    @staticmethod
    def get_venue_matches_with_numbers(venue_id: int):
        """
        Get all matches for a specific venue ordered by their venue-specific match number.
        """
        return Match.query.filter_by(venue_id=venue_id).filter(Match.venue_specific_match_number.isnot(None)).order_by(Match.venue_specific_match_number).all()
    
    @staticmethod
    def get_venue_specific_match_number(match_id: int) -> int:
        """
        Get the venue-specific match number for a match.
        """
        match = Match.query.get(match_id)
        if match and match.venue_specific_match_number:
            return match.venue_specific_match_number
        return 0  # Match not found or no venue-specific number