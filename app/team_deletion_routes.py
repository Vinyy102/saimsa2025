"""
Routes for team deletion functionality in group stage service
"""

from flask import Blueprint, request, jsonify
from .group_stage_service import GroupStageService

team_deletion_bp = Blueprint('team_deletion', __name__)

@team_deletion_bp.route('/api/group/team/<int:team_id>', methods=['DELETE'])
def delete_team_and_matches(team_id):
    """
    Delete a team and all its matches from the tournament.
    
    Args:
        team_id: The ID of the team to delete
        
    Returns:
        JSON response with deletion results
    """
    try:
        result = GroupStageService.delete_team_and_matches(team_id)
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error deleting team: {str(e)}'
        }), 500

@team_deletion_bp.route('/api/group/tournament/<int:tournament_id>/team/<int:team_id>', methods=['DELETE'])
def remove_team_from_tournament(team_id, tournament_id):
    """
    Remove a team from a specific tournament and delete all its matches in that tournament.
    
    Args:
        team_id: The ID of the team to remove
        tournament_id: The ID of the tournament to remove the team from
        
    Returns:
        JSON response with removal results
    """
    try:
        result = GroupStageService.remove_team_from_tournament(team_id, tournament_id)
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error removing team from tournament: {str(e)}'
        }), 500

@team_deletion_bp.route('/api/group/standings/team/<int:team_id>', methods=['DELETE'])
def delete_team_from_standings(team_id):
    """
    Delete a team from group standings and all its matches.
    This is an alias for delete_team_and_matches for convenience.
    
    Args:
        team_id: The ID of the team to delete from standings
        
    Returns:
        JSON response with deletion results
    """
    try:
        result = GroupStageService.delete_team_and_matches(team_id)
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error deleting team from standings: {str(e)}'
        }), 500