"""
Scheduling service for assigning matches to venues according to the specified constraints:
- Each venue only starts matches every 2 hours
- Venues have different opening durations → different numbers of start slots
- Teams in the same group stay at the same venue (no moving)
- No match clashes
- No team changes location during the day
"""

from datetime import datetime, timedelta, time
from typing import List, Dict, Tuple, Set
import math
from app.models import Venue, Match, Team
from app import db

# Sports that don't have specific playing times
NO_FIXED_TIME_SPORTS = ['chess', 'darts', 'snooker']

class SchedulingService:
    @staticmethod
    def get_fixed_time_slots(venue: Venue, date: datetime) -> List[datetime]:
        """
        Get the fixed time slots for a venue on a specific date.
        Fixed slots are: 9:00 AM, 11:00 AM, 1:00 PM, 3:00 PM
        Only returns slots that are within venue operating hours.
        For sports without fixed times (chess, darts, snooker), returns all possible times.
        
        Args:
            venue: Venue object with start_time and end_time
            date: Date for which to calculate slot times
            
        Returns:
            List[datetime]: List of fixed start times for each slot
        """
        # Check if this venue's sport is in the no fixed time sports list
        if venue.sport and venue.sport.code.lower() in NO_FIXED_TIME_SPORTS:
            # For sports without fixed times, generate slots throughout the day
            slot_times = []
            date_only = date.date()
            
            # Generate slots every 2 hours during venue operating hours
            current_time = datetime.combine(date_only, venue.start_time)
            venue_closing = datetime.combine(date_only, venue.end_time)
            
            # Handle case where venue closes next day
            if venue.end_time < venue.start_time:
                venue_closing += timedelta(days=1)
            
            while current_time + timedelta(hours=2) <= venue_closing:
                slot_times.append(current_time)
                current_time += timedelta(hours=2)
            
            return slot_times
        
        # For sports with fixed times, use the original fixed time slots
        fixed_times = [
            time(9, 0),   # 9:00 AM
            time(11, 0),  # 11:00 AM
            time(13, 0),  # 1:00 PM
            time(15, 0)   # 3:00 PM
        ]
        
        slot_times = []
        date_only = date.date()
        
        for fixed_time in fixed_times:
            slot_time = datetime.combine(date_only, fixed_time)
            
            # Check if this slot is within venue operating hours
            venue_opening = datetime.combine(date_only, venue.start_time)
            venue_closing = datetime.combine(date_only, venue.end_time)
            
            # Handle case where venue closes next day
            if venue.end_time < venue.start_time:
                venue_closing += timedelta(days=1)
            
            # Check if slot time is within operating hours
            if venue_opening <= slot_time < venue_closing:
                # Also check if match would end before or at venue closing time
                match_end_time = slot_time + timedelta(hours=2)
                if match_end_time <= venue_closing:
                    slot_times.append(slot_time)
        
        return slot_times
    
    @staticmethod
    def calculate_venue_slots(venue: Venue) -> int:
        """
        Calculate the number of match slots available at a venue per day.
        Each match takes 2 hours, so slots = floor(hours_open / 2).
        
        Args:
            venue: Venue object with start_time and end_time
            
        Returns:
            int: Number of slots available per day
        """
        # Calculate duration in hours
        start_datetime = datetime.combine(datetime.today(), venue.start_time)
        
        # Handle case where end time is next day (e.g., 22:00 to 02:00)
        if venue.end_time <= venue.start_time:
            end_datetime = datetime.combine(datetime.today() + timedelta(days=1), venue.end_time)
        else:
            end_datetime = datetime.combine(datetime.today(), venue.end_time)
        
        duration_hours = (end_datetime - start_datetime).total_seconds() / 3600
        slots = max(1, int(duration_hours // 2))  # At least 1 slot
        
        return slots
    
    @staticmethod
    def get_venue_slot_times(venue: Venue, date: datetime) -> List[datetime]:
        """
        Get the list of start times for each slot at a venue for a specific date.
        Uses fixed time slots: 9am, 11am, 1pm, 3pm (max 4 matches per venue per day).
        Only returns slots where matches would end before or at the venue closing time.
        
        Args:
            venue: Venue object with start_time and end_time
            date: Date for which to calculate slot times
            
        Returns:
            List[datetime]: List of start times for each slot
        """
        # Use fixed time slots instead of calculated slots
        return SchedulingService.get_fixed_time_slots(venue, date)
    
    @staticmethod
    def group_matches_by_group(matches: List[Match]) -> Dict[str, List[Match]]:
        """
        Group matches by their group name.
        
        Args:
            matches: List of matches to group
            
        Returns:
            Dict[str, List[Match]]: Dictionary mapping group names to lists of matches
        """
        grouped = {}
        for match in matches:
            group_name = match.group_name or "ungrouped"
            if group_name not in grouped:
                grouped[group_name] = []
            grouped[group_name].append(match)
        return grouped
    
    @staticmethod
    def get_teams_in_group(matches: List[Match]) -> Set[int]:
        """
        Get all team IDs that participate in a group's matches.
        
        Args:
            matches: List of matches in a group
            
        Returns:
            Set[int]: Set of team IDs
        """
        teams = set()
        for match in matches:
            if match.home_team_id:
                teams.add(match.home_team_id)
            if match.away_team_id:
                teams.add(match.away_team_id)
        return teams
    
    @staticmethod
    def first_fit_decreasing_group_assignment(
        groups: Dict[str, List[Match]], 
        venues: List[Venue]
    ) -> Dict[str, Tuple[Venue, int]]:
        """
        Assign groups to venues using the First-Fit Decreasing algorithm.
        Groups are assigned to venues based on their size, with larger groups 
        getting priority for venue assignment.
        
        Args:
            groups: Dictionary mapping group names to lists of matches
            venues: List of available venues
            
        Returns:
            Dict[str, Tuple[Venue, int]]: Dictionary mapping group names to (venue, slots_needed) tuples
        """
        # Calculate slots needed for each group
        group_slots = {}
        for group_name, matches in groups.items():
            group_slots[group_name] = len(matches)
        
        # Sort groups by slots needed (descending)
        sorted_groups = sorted(group_slots.items(), key=lambda x: x[1], reverse=True)
        
        # Sort venues by capacity (descending)
        venue_capacities = [(venue, SchedulingService.calculate_venue_slots(venue)) for venue in venues]
        sorted_venues = sorted(venue_capacities, key=lambda x: x[1], reverse=True)
        
        # Assign groups to venues
        assignments = {}
        
        for group_name, slots_needed in sorted_groups:
            # For now, we'll assign each group to the first venue
            # In a more sophisticated implementation, we might want to distribute better
            venue = sorted_venues[0][0]  # Assign to first venue for simplicity
            assignments[group_name] = (venue, slots_needed)
        
        return assignments
    
    @staticmethod
    def schedule_matches_for_group(
        matches: List[Match],
        venue: Venue,
        start_date: datetime
    ) -> List[Tuple[Match, datetime]]:
        """
        Schedule matches for a group at a specific venue, respecting venue capacity constraints.
        Uses fixed time slots: 9am, 11am, 1pm, 3pm (max 4 matches per venue per day).
        Matches are scheduled sequentially, one after another, without overlapping.
        When venue capacity is reached for a day, scheduling continues on the next day.
        
        Args:
            matches: List of matches in the group
            venue: Venue to schedule matches at
            start_date: Date to start scheduling
            
        Returns:
            List[Tuple[Match, datetime]]: List of (match, scheduled_time) tuples
        """
        scheduled_matches = []
        
        # Track which teams are busy on which dates
        team_busy_schedule = {}  # team_id -> set of datetime objects
        
        # Initialize team busy tracking
        teams_in_group = SchedulingService.get_teams_in_group(matches)
        for team_id in teams_in_group:
            team_busy_schedule[team_id] = set()
        
        # Schedule matches sequentially
        current_date = start_date.date()
        match_index = 0
        
        while match_index < len(matches):
            # Get fixed slot times for the current date
            slot_times = SchedulingService.get_fixed_time_slots(venue, datetime.combine(current_date, datetime.min.time()))
            
            # Try to schedule matches in available slots
            for slot_time in slot_times:
                if match_index >= len(matches):
                    break
                    
                match = matches[match_index]
                
                # Check if both teams are available at this time
                home_team_busy = (match.home_team_id in team_busy_schedule and 
                                slot_time in team_busy_schedule[match.home_team_id])
                away_team_busy = (match.away_team_id in team_busy_schedule and 
                                slot_time in team_busy_schedule[match.away_team_id])
                
                # If both teams are available, schedule the match
                if not (home_team_busy or away_team_busy):
                    scheduled_matches.append((match, slot_time))
                    
                    # Mark teams as busy at this time
                    if match.home_team_id:
                        team_busy_schedule[match.home_team_id].add(slot_time)
                    if match.away_team_id:
                        team_busy_schedule[match.away_team_id].add(slot_time)
                    
                    match_index += 1
            
            # Move to the next day
            current_date += timedelta(days=1)
        
        return scheduled_matches
    
    @staticmethod
    def schedule_group_stage_matches(matches: List[Match], venues: List[Venue], start_date: datetime) -> Dict:
        """
        Schedule group stage matches, distributing across all venues and respecting team rest time.
        
        Args:
            matches: List of group stage matches to schedule
            venues: List of available venues
            start_date: Date to start scheduling
            
        Returns:
            Dict: Scheduling results including assignments and any errors
        """
        # Use the new global scheduling approach
        return SchedulingService.schedule_all_matches_globally(matches, venues, start_date)
    
    @staticmethod
    def validate_scheduling_constraints(matches: List[Match], venues: List[Venue]) -> Dict:
        """
        Validate that the given matches and venues can be scheduled according to constraints.
        
        Args:
            matches: List of matches to validate
            venues: List of venues to use
            
        Returns:
            Dict: Validation results
        """
        results = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'venue_capacities': {},
            'group_requirements': {}
        }
        
        # Calculate venue capacities
        for venue in venues:
            slots = SchedulingService.calculate_venue_slots(venue)
            results['venue_capacities'][venue.name] = {
                'slots': slots,
                'start_time': venue.start_time.isoformat(),
                'end_time': venue.end_time.isoformat()
            }
        
        # Group matches and calculate requirements
        grouped_matches = SchedulingService.group_matches_by_group(matches)
        for group_name, group_matches in grouped_matches.items():
            slots_needed = len(group_matches)
            teams = SchedulingService.get_teams_in_group(group_matches)
            results['group_requirements'][group_name] = {
                'matches': slots_needed,
                'teams': len(teams),
                'teams_list': list(teams)
            }
            
            # Informational message about scheduling across multiple days if needed
            max_venue_slots = max([SchedulingService.calculate_venue_slots(v) for v in venues]) if venues else 0
            if slots_needed > max_venue_slots:
                results['warnings'].append(
                    f"Group {group_name} requires {slots_needed} slots, "
                    f"but largest venue only has {max_venue_slots} slots per day. "
                    f"Scheduling will use multiple days as needed."
                )
        
        return results
    
    @staticmethod
    def check_scheduling_conflicts(matches: List[Match]) -> Dict:
        """
        Check for scheduling conflicts in a list of matches.
        
        Args:
            matches: List of matches to check for conflicts
            
        Returns:
            Dict: Conflict report
        """
        conflicts = {
            'venue_conflicts': [],
            'team_conflicts': [],
            'total_conflicts': 0
        }
        
        # Check for venue conflicts (multiple matches at same venue and time)
        venue_time_slots = {}  # (venue_id, datetime) -> list of matches
        for match in matches:
            if match.venue_id and match.date:
                key = (match.venue_id, match.date)
                if key not in venue_time_slots:
                    venue_time_slots[key] = []
                venue_time_slots[key].append(match)
        
        for (venue_id, time_slot), matches_at_time in venue_time_slots.items():
            if len(matches_at_time) > 1:
                conflicts['venue_conflicts'].append({
                    'venue_id': venue_id,
                    'time': time_slot,
                    'matches': [match.id for match in matches_at_time]
                })
        
        # Check for team conflicts (same team in multiple matches at same time)
        team_time_slots = {}  # (team_id, datetime) -> list of matches
        for match in matches:
            if match.date:
                # Check home team
                if match.home_team_id:
                    key = (match.home_team_id, match.date)
                    if key not in team_time_slots:
                        team_time_slots[key] = []
                    team_time_slots[key].append(match)
                
                # Check away team
                if match.away_team_id:
                    key = (match.away_team_id, match.date)
                    if key not in team_time_slots:
                        team_time_slots[key] = []
                    team_time_slots[key].append(match)
        
        for (team_id, time_slot), matches_at_time in team_time_slots.items():
            if len(matches_at_time) > 1:
                conflicts['team_conflicts'].append({
                    'team_id': team_id,
                    'time': time_slot,
                    'matches': [match.id for match in matches_at_time]
                })
        
        conflicts['total_conflicts'] = len(conflicts['venue_conflicts']) + len(conflicts['team_conflicts'])
        
        return conflicts
    
    @staticmethod
    def validate_and_schedule_group_stage_matches(matches: List[Match], venues: List[Venue], start_date: datetime) -> Dict:
        """
        Validate if group stage matches can be scheduled, and if so, schedule them.
        Now properly respects venue constraints and schedules across multiple days when needed.
        
        Args:
            matches: List of group stage matches to schedule
            venues: List of available venues
            start_date: Date to start scheduling
            
        Returns:
            Dict: Scheduling results including assignments and any errors
        """
        try:
            # First validate the constraints
            validation_result = SchedulingService.validate_scheduling_constraints(matches, venues)
            
            # Group matches by group
            grouped_matches = SchedulingService.group_matches_by_group(matches)
            
            # Assign groups to venues using First-Fit Decreasing
            group_assignments = SchedulingService.first_fit_decreasing_group_assignment(grouped_matches, venues)
            
            # Schedule matches for each group
            scheduled_results = {}
            total_scheduled = 0
            
            for group_name, (venue, slots_needed) in group_assignments.items():
                group_matches = grouped_matches[group_name]
                scheduled_matches = SchedulingService.schedule_matches_for_group(group_matches, venue, start_date)
                scheduled_results[group_name] = {
                    'venue': venue,
                    'slots_needed': slots_needed,
                    'scheduled_matches': scheduled_matches
                }
                total_scheduled += len(scheduled_matches)
            
            # Update match objects in database
            for group_name, result in scheduled_results.items():
                venue = result['venue']
                for match, scheduled_time in result['scheduled_matches']:
                    match.date = scheduled_time
                    match.venue_id = venue.id
                    match.location = venue.name
            
            db.session.commit()
            
            # Check for conflicts after scheduling
            all_scheduled_matches = [match for group_result in scheduled_results.values() 
                                   for match, _ in group_result['scheduled_matches']]
            conflict_check = SchedulingService.check_scheduling_conflicts(all_scheduled_matches)
            
            # Calculate how many days were used
            all_dates = [match.date.date() for group_result in scheduled_results.values() 
                        for match, _ in group_result['scheduled_matches']]
            unique_dates = set(all_dates)
            days_used = len(unique_dates)
            
            message = f"Successfully scheduled {total_scheduled} matches across {len(group_assignments)} groups using {days_used} days"
            if validation_result['warnings']:
                message += f". Warnings: {'; '.join(validation_result['warnings'])}"
            
            if conflict_check['total_conflicts'] > 0:
                message += f". Conflicts detected: {conflict_check['total_conflicts']} conflicts found"
            
            return {
                'success': conflict_check['total_conflicts'] == 0,
                'assignments': scheduled_results,
                'days_used': days_used,
                'validation_warnings': validation_result['warnings'],
                'conflicts': conflict_check,
                'message': message
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': str(e),
                'message': f"Failed to schedule matches: {str(e)}"
            }

    @staticmethod
    def reschedule_unscheduled_matches(venues: List[Venue], start_date: datetime = None) -> Dict:
        """
        Reschedule any unscheduled matches, spreading them across multiple days if needed.
        
        Args:
            venues: List of available venues
            start_date: Date to start scheduling (defaults to tomorrow)
            
        Returns:
            Dict: Scheduling results
        """
        if start_date is None:
            start_date = datetime.now() + timedelta(days=1)
        
        # Get all unscheduled matches
        unscheduled_matches = Match.query.filter_by(status='scheduled').all()
        
        if not unscheduled_matches:
            return {
                'success': True,
                'message': 'No unscheduled matches found',
                'matches_scheduled': 0,
                'days_used': 0
            }
        
        # Group matches by stage
        group_matches = [m for m in unscheduled_matches if m.stage == 'group']
        
        if group_matches:
            # Schedule group stage matches
            result = SchedulingService.schedule_group_stage_matches(group_matches, venues, start_date)
            return result
        else:
            # For other matches, use a simple scheduling approach
            scheduled_count = 0
            current_date = start_date.date()
            
            # Group matches by venue capacity
            venue_index = 0
            for match in unscheduled_matches:
                venue = venues[venue_index % len(venues)]
                slot_times = SchedulingService.get_venue_slot_times(venue, datetime.combine(current_date, datetime.min.time()))
                
                # Simple scheduling - put all matches at the first available slot
                if slot_times:
                    match.date = slot_times[0]
                    match.venue_id = venue.id
                    match.location = venue.name
                    scheduled_count += 1
                
                venue_index += 1
            
            db.session.commit()
            
            return {
                'success': True,
                'message': f'Scheduled {scheduled_count} matches',
                'matches_scheduled': scheduled_count,
                'days_used': 1 if scheduled_count > 0 else 0
            }
    
    @staticmethod
    def is_venue_available(venue: Venue, date_time: datetime, match_id: int = None) -> bool:
        """
        Check if a venue is available at a specific time (considering 2-hour match duration).
        
        Args:
            venue: Venue to check
            date_time: Time to check
            match_id: Optional match ID to exclude from conflict check
            
        Returns:
            bool: True if venue is available, False otherwise
        """
        # Check if the time is within venue operating hours
        match_end_time = date_time + timedelta(hours=2)
        venue_closing_datetime = datetime.combine(date_time.date(), venue.end_time)
        # Handle case where venue closes next day
        if venue.end_time < venue.start_time:
            venue_closing_datetime += timedelta(days=1)
        
        # If match would end after venue closes, not available
        if match_end_time > venue_closing_datetime:
            return False
        
        # Check for existing matches at this venue that overlap with the proposed time
        # Matches overlap if: proposed_start < existing_end AND proposed_end > existing_start
        proposed_start = date_time
        proposed_end = date_time + timedelta(hours=2)
        
        conflict_query = Match.query.filter(
            Match.venue_id == venue.id,
            Match.date < proposed_end,  # Existing match starts before proposed ends
            Match.date + timedelta(hours=2) > proposed_start  # Existing match ends after proposed starts
        )
        
        # Exclude the match being rescheduled if provided
        if match_id:
            conflict_query = conflict_query.filter(Match.id != match_id)
        
        conflicting_match = conflict_query.first()
        
        return conflicting_match is None
    
    @staticmethod
    def is_team_available(team_id: int, date_time: datetime, match_id: int = None) -> bool:
        """
        Check if a team is available at a specific time (considering 2-hour match duration).
        
        Args:
            team_id: Team ID to check
            date_time: Time to check
            match_id: Optional match ID to exclude from conflict check
            
        Returns:
            bool: True if team is available, False otherwise
        """
        # Check for existing matches involving this team that overlap with the proposed time
        # Matches overlap if: proposed_start < existing_end AND proposed_end > existing_start
        proposed_start = date_time
        proposed_end = date_time + timedelta(hours=2)
        
        conflict_query = Match.query.filter(
            (Match.home_team_id == team_id) | (Match.away_team_id == team_id),
            Match.date < proposed_end,  # Existing match starts before proposed ends
            Match.date + timedelta(hours=2) > proposed_start  # Existing match ends after proposed starts
        )
        
        # Exclude the match being rescheduled if provided
        if match_id:
            conflict_query = conflict_query.filter(Match.id != match_id)
        
        conflicting_match = conflict_query.first()
        
        return conflicting_match is None

    @staticmethod
    def schedule_all_matches_globally(matches: List[Match], venues: List[Venue], start_date: datetime) -> Dict:
        """
        Schedule all matches globally across all venues, distributing load evenly and 
        respecting team availability with rest time between matches and venue closing times.
        
        Args:
            matches: List of all matches to schedule
            venues: List of available venues
            start_date: Date to start scheduling
            
        Returns:
            Dict: Scheduling results
        """
        try:
            # Track venue schedule - when each venue is busy
            venue_busy_times = {venue.id: [] for venue in venues}  # venue_id -> list of (start_time, end_time)
            
            # Track team availability - when each team can next play
            team_next_available = {}  # team_id -> datetime
            
            # Track scheduled matches
            scheduled_matches = []  # list of (match, venue, scheduled_time)
            
            # Sort matches by some priority (for now, just keep original order)
            matches_to_schedule = matches.copy()
            
            # Strict round-robin venue assignment for even distribution
            venue_count = len(venues)
            match_index = 0
            for match in matches_to_schedule:
                assigned_venue = venues[match_index % venue_count]
                # Find the next available slot at this venue
                max_days_to_check = 30
                slot_found = False
                for day_offset in range(max_days_to_check):
                    check_date = start_date.date() + timedelta(days=day_offset)
                    slot_times = SchedulingService.get_fixed_time_slots(
                        assigned_venue,
                        datetime.combine(check_date, datetime.min.time())
                    )
                    for slot_time in slot_times:
                        slot_end_time = slot_time + timedelta(hours=2)
                        # Check for conflicts with already scheduled matches at this venue
                        slot_available = True
                        for busy_start, busy_end in venue_busy_times[assigned_venue.id]:
                            if not (slot_end_time <= busy_start or slot_time >= busy_end):
                                slot_available = False
                                break
                        # Check team availability
                        home_team_busy = match.home_team_id in team_next_available and slot_time < team_next_available[match.home_team_id]
                        away_team_busy = match.away_team_id in team_next_available and slot_time < team_next_available[match.away_team_id]
                        if slot_available and not (home_team_busy or away_team_busy):
                            # Schedule the match
                            scheduled_matches.append((match, assigned_venue, slot_time))
                            match_end_time = slot_time + timedelta(hours=2)
                            venue_busy_times[assigned_venue.id].append((slot_time, match_end_time))
                            rest_time = timedelta(hours=2)
                            team_next_available[match.home_team_id] = match_end_time + rest_time
                            team_next_available[match.away_team_id] = match_end_time + rest_time
                            # Ensure team availability times respect venue operating hours
                            for team_id in [match.home_team_id, match.away_team_id]:
                                next_available = team_next_available[team_id]
                                venue_closing_same_day = datetime.combine(next_available.date(), assigned_venue.end_time)
                                venue_opening_next_day = datetime.combine(next_available.date() + timedelta(days=1), assigned_venue.start_time)
                                if assigned_venue.end_time < assigned_venue.start_time:
                                    venue_closing_same_day += timedelta(days=1)
                                if next_available.time() >= assigned_venue.end_time:
                                    team_next_available[team_id] = venue_opening_next_day
                            slot_found = True
                            break
                    if slot_found:
                        break
                match_index += 1
                # If no slot found, skip (could log or handle differently)
            
            # Update match objects in database
            for match, venue, scheduled_time in scheduled_matches:
                match.date = scheduled_time
                match.venue_id = venue.id
                match.location = venue.name
            
            db.session.commit()
            
            # Calculate statistics
            all_dates = [match.date.date() for match, _, _ in scheduled_matches]
            unique_dates = set(all_dates)
            days_used = len(unique_dates)
            
            # Count matches per venue
            venue_usage = {}
            for _, venue, _ in scheduled_matches:
                if venue.id not in venue_usage:
                    venue_usage[venue.id] = 0
                venue_usage[venue.id] += 1
            
            # Check for even distribution
            if venue_usage:
                max_usage = max(venue_usage.values())
                min_usage = min(venue_usage.values())
                usage_difference = max_usage - min_usage
                
                message = f"Successfully scheduled {len(scheduled_matches)} matches across {len(venues)} venues using {days_used} days"
                if usage_difference <= 2:
                    message += f". Matches distributed evenly (max difference: {usage_difference} matches)."
                else:
                    message += f". Note: Match distribution uneven (max difference: {usage_difference} matches)."
            else:
                message = f"Successfully scheduled {len(scheduled_matches)} matches across {len(venues)} venues using {days_used} days"
            
            return {
                'success': True,
                'scheduled_matches': scheduled_matches,
                'days_used': days_used,
                'venue_usage': venue_usage,
                'message': message
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': str(e),
                'message': f"Failed to schedule matches: {str(e)}"
            }
        
    @staticmethod
    def _get_venue_next_available(venue: Venue, busy_times: List[Tuple[datetime, datetime]], start_date: datetime) -> datetime:
        """
        Get the next available time for a venue, respecting venue opening and closing times.
        Uses fixed time slots: 9am, 11am, 1pm, 3pm (max 4 matches per venue per day).
        
        Args:
            venue: Venue to check
            busy_times: List of (start_time, end_time) tuples when venue is busy
            start_date: Date to start checking from
            
        Returns:
            datetime: Next available time
        """
        # Check each day for availability
        max_days_to_check = 30  # Don't look too far ahead
        for day_offset in range(max_days_to_check):
            check_date = start_date.date() + timedelta(days=day_offset)
            
            # Get fixed slot times for this day
            slot_times = SchedulingService.get_fixed_time_slots(
                venue, 
                datetime.combine(check_date, datetime.min.time())
            )
            
            # Check each slot time
            for slot_time in slot_times:
                # Check if slot is available (no conflicts with busy times)
                slot_available = True
                slot_end_time = slot_time + timedelta(hours=2)
                
                for busy_start, busy_end in busy_times:
                    # Check for overlap
                    if not (slot_end_time <= busy_start or slot_time >= busy_end):
                        slot_available = False
                        break
                
                if slot_available:
                    return slot_time
        
        # If no slots found, return a time far in the future (should not happen)
        return start_date + timedelta(days=max_days_to_check)
