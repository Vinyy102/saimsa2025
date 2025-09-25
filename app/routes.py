from flask import send_file, jsonify, make_response, session, abort
import io, json
import random
from flask import Blueprint, render_template, request, redirect, url_for, flash

from flask_login import login_required, current_user
from .auth import get_current_sport_bind, main_admin_required, management_admin_required, sports_admin_required
from . import db
from .models import Team, Player, Match, Venue, Sport, Tournament, Event
from .match_service import MatchService
from .multi_sport_service import MultiSportService
from .group_stage_service import GroupStageService
from .knockout_service import KnockoutService
from .scheduling_service import SchedulingService
from .database_service import sport_database_required
from .services.tournament_service import TournamentService
from .database_service import get_teams, get_team, get_players, get_matches, get_venues, SportDatabaseService, DatabaseAccessError
from datetime import datetime, timedelta
import math 
import traceback
from sqlalchemy.orm import joinedload
from .forms import LoginForm, RegistrationForm, ChangePasswordForm, CreateAdminForm, TeamForm
from .match_id_service import MatchIdService


main = Blueprint('main', __name__)

@main.route('/tournament_report')
@login_required
@sport_database_required
def tournament_report():
    """
    Generate a comprehensive PDF report of the entire tournament
    including teams, venues, matches, results, and knockout bracket.
    """
    # Get all data needed for the report
    teams = get_teams()
    venues = get_venues()
    matches = get_matches()
    
    # Filter knockout matches separately
    knockout_matches = [m for m in matches if m.stage in ['knockout', 'main_bracket']]
    
    # Create PDF document
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from io import BytesIO
    
    styles = getSampleStyleSheet()
    story = []
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=1  # Center alignment
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        spaceAfter=12,
        textColor=colors.darkblue
    )
    subheading_style = ParagraphStyle(
        'CustomSubHeading',
        parent=styles['Heading3'],
        fontSize=14,
        spaceAfter=10,
        textColor=colors.darkgreen
    )
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=6
    )
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4)
    
    team_data = [["Team Name", "Coach"]]
    for team in teams:
        team_data.append([team.name, team.coach or 'N/A'])
    team_table = Table(team_data)
    team_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(team_table)
    story.append(Spacer(1, 20))
    
    # Venues section
    story.append(Paragraph("Venues:", heading_style))
    venue_data = [["Name", "Location", "Capacity"]]
    for venue in venues:
        venue_data.append([venue.name, venue.location, str(venue.capacity)])
    
    venue_table = Table(venue_data)
    venue_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(venue_table)
    story.append(Spacer(1, 20))
    
    # All Matches section
    story.append(Paragraph("All Matches & Results:", heading_style))
    match_data = [["Date", "Home Team", "Away Team", "Score", "Status", "Stage", "Venue"]]
    for match in matches:
        score = f"{match.home_score}-{match.away_score}" if match.status == 'completed' else "N/A"
        match_data.append([
            match.date.strftime('%Y-%m-%d %H:%M') if match.date else 'N/A',
            match.home_team.name if match.home_team else 'TBD',
            match.away_team.name if match.away_team else 'TBD',
            score,
            match.status,
            match.stage,
            match.venue.name if match.venue else 'N/A'
        ])
    
    match_table = Table(match_data)
    match_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 0), (-1, -1), 8)
    ]))
    story.append(match_table)
    story.append(PageBreak())
    
    # Knockout Bracket section
    story.append(Paragraph("Knockout Bracket", title_style))
    story.append(Spacer(1, 20))
    
    # Group knockout matches by round
    rounds = {}
    for match in knockout_matches:
        if match.round_number not in rounds:
            rounds[match.round_number] = []
        rounds[match.round_number].append(match)
    
    # Add bracket visualization
    if rounds:
        # Sort rounds by round number
        sorted_rounds = sorted(rounds.items())
        
        for round_num, round_matches in sorted_rounds:
            # Skip third place matches for now, we'll handle them separately
            main_matches = [m for m in round_matches if not m.is_third_place]
            third_place_matches = [m for m in round_matches if m.is_third_place]
            
            if main_matches:
                # Determine round name
                num_teams = len(main_matches) * 2
                if round_num == max(rounds.keys()) and not third_place_matches:
                    round_name = "Final"
                elif num_teams == 4:
                    round_name = "Semi-Finals"
                elif num_teams == 8:
                    round_name = "Quarter-Finals"
                elif num_teams == 16:
                    round_name = "Round of 16"
                else:
                    round_name = f"Round of {num_teams}"
                
                story.append(Paragraph(f"{round_name} (Round {round_num})", subheading_style))
                
                # Create match table for this round
                round_data = [["Match", "Home Team", "Score", "Away Team", "Status"]]
                for i, match in enumerate(main_matches):
                    score = f"{match.home_score}-{match.away_score}" if match.status == 'completed' else "N/A"
                    round_data.append([
                        str(i + 1),
                        match.home_team.name if match.home_team else 'TBD',
                        score,
                        match.away_team.name if match.away_team else 'TBD',
                        match.status
                    ])
                
                round_table = Table(round_data)
                round_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.darkgreen),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTSIZE', (0, 0), (-1, -1), 9)
                ]))
                story.append(round_table)
                story.append(Spacer(1, 15))
            
            # Handle third place match separately
            if third_place_matches:
                story.append(Paragraph("Third Place Match", subheading_style))
                tp_data = [["Home Team", "Score", "Away Team", "Status"]]
                for match in third_place_matches:
                    score = f"{match.home_score}-{match.away_score}" if match.status == 'completed' else "N/A"
                    tp_data.append([
                        match.home_team.name if match.home_team else 'TBD',
                        score,
                        match.away_team.name if match.away_team else 'TBD',
                        match.status
                    ])
                
                tp_table = Table(tp_data)
                tp_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.darkorange),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.lightyellow),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTSIZE', (0, 0), (-1, -1), 9)
                ]))
                story.append(tp_table)
                story.append(Spacer(1, 15))
    
    # Build PDF
    doc.build(story)
    buf.seek(0)
    
    # Return PDF as response
    response = make_response(buf.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'attachment; filename=tournament_report.pdf'
    return response


@main.route('/download_results/<int:tournament_id>')
@login_required
def download_results(tournament_id):
    try:
        from reportlab.pdfgen import canvas
        
        tournament = Tournament.query.get_or_404(tournament_id)
        matches = Match.query.filter_by(tournament_id=tournament_id).all()
        
        # Filter completed matches for results
        completed_matches = [match for match in matches if match.status == 'completed' or match.home_score is not None]
        
        output = io.BytesIO()
        pdf = canvas.Canvas(output)
        pdf.setTitle(f"Tournament Results - {tournament.name}")
        
        # Add tournament header
        pdf.drawString(100, 800, f"Tournament: {tournament.name}")
        pdf.drawString(100, 780, f"Sport: {tournament.sport.name if tournament.sport else 'Unknown'}")
        pdf.drawString(100, 760, f"Results Report")
        pdf.drawString(100, 740, "=" * 50)
        
        y_position = 720
        
        # Add match results
        for match in completed_matches:
            if y_position < 100:  # Start new page if needed
                pdf.showPage()
                y_position = 800
                
            pdf.drawString(100, y_position, f"Match ID: {match.id}")
            y_position -= 20
            
            home_team_name = match.home_team.name if match.home_team else "TBD"
            away_team_name = match.away_team.name if match.away_team else "TBD"
            
            pdf.drawString(120, y_position, f"{home_team_name} vs {away_team_name}")
            y_position -= 15
            
            score_text = f"Score: {match.home_score if match.home_score is not None else 'N/A'} - {match.away_score if match.away_score is not None else 'N/A'}"
            pdf.drawString(140, y_position, score_text)
            y_position -= 15
            
            if match.stage:
                pdf.drawString(140, y_position, f"Stage: {match.stage}")
                y_position -= 15
                
            if match.group_name:
                pdf.drawString(140, y_position, f"Group: {match.group_name}")
                y_position -= 15
                
            y_position -= 10  # Extra space between matches
        
        # Add standings if group stage tournament
        if tournament.group_stage_enabled:
            pdf.showPage()
            pdf.drawString(100, 800, "Group Standings")
            pdf.drawString(100, 780, "=" * 30)
            # Note: Actual standings calculation would require more complex logic
            # This is a placeholder for where standings would be added
        
        pdf.save()
        output.seek(0)

        response = make_response(output.getvalue())
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename=tournament_{tournament_id}_results.pdf'
        
        return response
        
    except Exception as e:
        flash(f'Error generating results download: {str(e)}', 'danger')
        return redirect(url_for('main.tournament_management'))


@main.route('/download_venue_matches/<int:venue_id>')
@login_required
def download_venue_matches(venue_id):
    """Download matches for a specific venue as PDF"""
    # Only main admins can download venue matches
    if not current_user.can_manage_admins():
        flash('You do not have permission to download venue matches.', 'danger')
        return redirect(url_for('main.venues'))
    
    try:
        # Get the venue
        venue = Venue.query.get_or_404(venue_id)
        
        # Get all matches for this venue ordered by date
        matches = Match.query.filter_by(venue_id=venue_id).order_by(Match.date).all()
        
        # Create PDF content
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors
        from io import BytesIO
        
        styles = getSampleStyleSheet()
        story = []
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1  # Center alignment
        )
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            textColor=colors.darkblue
        )
        buf = BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4)
        
        # Title
        story.append(Paragraph(f"SAIMSA Tournament - Matches at {venue.name}", title_style))
        story.append(Spacer(1, 20))
        
        # Venue info
        story.append(Paragraph(f"Venue: {venue.name}", heading_style))
        story.append(Paragraph(f"Location: {venue.location}", styles['Normal']))
        
        # Safely handle sports information
        try:
            if hasattr(venue, 'sports') and venue.sports:
                sport_names = [sport.name for sport in venue.sports]
                story.append(Paragraph(f"Sports: {', '.join(sport_names)}", styles['Normal']))
            else:
                story.append(Paragraph("Sports: Not specified", styles['Normal']))
        except Exception as e:
            story.append(Paragraph("Sports: Error retrieving sports information", styles['Normal']))
        
        story.append(Spacer(1, 20))
        
        # Matches section
        story.append(Paragraph(f"Matches Schedule ({len(matches)} matches)", heading_style))
        
        if matches:
            match_data = [["Date & Time", "Home Team", "Away Team", "Tournament", "Score", "Status"]]
            for match in matches:
                score = f"{match.home_score}-{match.away_score}" if match.status == 'completed' else "N/A"
                home_team_name = match.home_team.name if match.home_team else 'TBD'
                away_team_name = match.away_team.name if match.away_team else 'TBD'
                tournament_name = match.tournament.name if match.tournament else 'N/A'
                match_data.append([
                    match.date.strftime('%Y-%m-%d %H:%M') if match.date else 'N/A',
                    home_team_name,
                    away_team_name,
                    tournament_name,
                    score,
                    match.status
                ])
            
            match_table = Table(match_data)
            match_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 0), (-1, -1), 8)
            ]))
            story.append(match_table)
        else:
            story.append(Paragraph("No matches scheduled for this venue.", styles['Normal']))
        
        # Build PDF
        doc.build(story)
        buf.seek(0)
        
        # Create response
        from flask import make_response
        response = make_response(buf.getvalue())
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename=venue_{venue_id}_matches.pdf'
        
        return response
        
    except Exception as e:
        flash(f'Error generating venue matches download: {str(e)}', 'danger')
        return redirect(url_for('main.venues'))


@main.route('/')
def index():
    # Show a landing page that prompts user to select a sport or login
    sport_bind = get_current_sport_bind()
    sports = Sport.query.order_by(Sport.name.asc()).all()
    
    # If user is not authenticated, show public landing page
    if not current_user.is_authenticated:
        return render_template('index.html', sports=sports)
    
    # If user is authenticated but no sport selected, show sport selection
    if not sport_bind:
        # If there's only one sport, automatically select it
        if len(sports) == 1:
            session['selected_sport'] = sports[0].code
            flash(f'Automatically selected {sports[0].name} as the sport.', 'info')
            return redirect(url_for('main.index'))
        elif len(sports) > 1:
            flash('Please select a sport to continue.', 'info')
            return render_template('index.html', sports=sports, show_sport_selection=True)
        else:
            flash('No sports available in the system.', 'warning')
            return render_template('index.html', sports=[])
    
    try:
        # Only show data for the currently selected sport bind
        teams = get_teams()
        matches = Match.query.order_by(Match.date.desc()).limit(5).all()
        selected_sport = Sport.query.filter_by(code=sport_bind).first()
        return render_template('index.html', matches=matches, teams=teams, selected_sport=selected_sport)
    except DatabaseAccessError:
        flash('Please select a sport to continue.', 'info')
        return render_template('index.html', sports=sports, show_sport_selection=True)

@main.route('/teams')
def teams():
    # Get search query from request args
    search_query = request.args.get('search', '').strip()
    
    # Show all teams from all sports
    # Get all teams with their associated sports
    if search_query:
        # Search teams by name, coach, or country
        all_teams = Team.query.join(Sport).filter(
            db.or_(
                Team.name.ilike(f'%{search_query}%'),
                Team.coach.ilike(f'%{search_query}%'),
                Team.country.ilike(f'%{search_query}%')
            )
        ).all()
    else:
        # Get all teams with their associated sports
        all_teams = Team.query.join(Sport).all()
    
    # Create teams_ann with team and sport information
    teams_ann = [{
        'team': t,
        'sport_name': t.sport.name if t.sport else 'Unknown',
    } for t in all_teams]
    
    # For display purposes, we'll show all sports as selected
    selected_sport = None  # No specific sport selected since we're showing all
    
    return render_template('teams/teams.html', teams_ann=teams_ann, selected_sport=selected_sport, search_query=search_query)


@main.route('/teams/delete/<int:team_id>', methods=['POST'])
@login_required
def delete_team(team_id):
    # Only main admins can delete teams
    if not current_user.can_manage_admins():
        flash('You do not have permission to delete teams.', 'danger')
        return redirect(url_for('main.teams'))

    team = Team.query.get_or_404(team_id)
    if not team:
        flash('Team not found.', 'warning')
        return redirect(url_for('main.teams'))
    
    # Store team name for audit log before deletion
    team_name = team.name
    
    db.session.delete(team)
    db.session.commit()
    
    # Log the team deletion
    from .audit_service import AuditService
    AuditService.log_team_deletion(
        team_id=team_id,
        team_name=team_name
    )
    
    flash('Team deleted.', 'success')
    return redirect(url_for('main.teams'))

@main.route('/teams/delete_all', methods=['POST'])
@login_required
def delete_all_teams():
    # Only main admins can delete teams
    if not current_user.can_manage_admins():
        flash('You do not have permission to delete teams.', 'danger')
        return redirect(url_for('main.teams'))

    try:
        # First, set home_team_id and away_team_id to NULL in matches table
        # This removes the foreign key references that would prevent team deletion
        from app.models import Match
        matches_updated = 0
        matches_updated += Match.query.filter(Match.home_team_id.isnot(None)).update({Match.home_team_id: None})
        matches_updated += Match.query.filter(Match.away_team_id.isnot(None)).update({Match.away_team_id: None})
        
        # Commit the changes to update matches
        db.session.commit()
        
        # Then, delete all entries in the tournament_teams association table
        # This removes the foreign key references that would prevent team deletion
        from app.models import tournament_teams
        deleted_associations = db.session.execute(tournament_teams.delete()).rowcount
        
        # Now we can safely delete all teams
        deleted = Team.query.delete()
        db.session.commit()
        
        # Log the bulk team deletion
        from .audit_service import AuditService
        AuditService.log_action(
            action='DELETE_ALL',
            entity_type='Team',
            entity_id=None,
            details={
                'count': deleted, 
                'associations_deleted': deleted_associations,
                'matches_updated': matches_updated
            }
        )
        
        flash(f'Deleted {deleted} team(s), {deleted_associations} tournament associations, and updated {matches_updated} matches.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting teams: {str(e)}', 'danger')
    
    return redirect(url_for('main.teams'))

@main.route('/team/<int:team_id>')
def team_detail(team_id):
    team = Team.query.get_or_404(team_id)
    players = Player.query.filter_by(team_id=team_id).all()
    matches = Match.query.filter(
        (Match.home_team_id == team_id) | (Match.away_team_id == team_id)
    ).order_by(Match.date).all()
    
    # Get the sport for display
    selected_sport = team.sport if team.sport else None
    
    return render_template('teams/team_detail.html', team=team, players=players, matches=matches, selected_sport=selected_sport)

@main.route('/create_team', methods=['GET', 'POST'])
@login_required
@sport_database_required
def create_team():
    """Create a new team - main admin only"""
    # Only main admins can create teams
    if not current_user.can_manage_admins():
        flash('You do not have permission to create teams.', 'danger')
        return redirect(url_for('main.teams'))

    form = TeamForm()

    # Get all sports to display in the dropdown
    all_sports = Sport.query.all()

    # Restrict sport selection to the currently selected sport/database
    sport_bind = get_current_sport_bind()
    selected_sport = Sport.query.filter_by(code=sport_bind).first() if sport_bind else None
    if not selected_sport:
        flash('Please select a sport/database first.', 'warning')
        return redirect(url_for('main.index'))

    # Only allow the current sport in choices and pre-select it
    form.sport.choices = [(selected_sport.code, selected_sport.name)]
    if not form.sport.data:
        form.sport.data = selected_sport.code

    if form.validate_on_submit():
        if form.sport.data != selected_sport.code:
            flash('Invalid sport selection for current database.', 'danger')
            return render_template('create/create_team.html', form=form, selected_sport=selected_sport, sports=all_sports)
        selected_code = form.sport.data
        sport = Sport.query.filter_by(code=selected_code).first()
        if not sport:
            flash('Invalid sport selected.', 'danger')
            return render_template('create/create_team.html', form=form, selected_sport=selected_sport, sports=all_sports)
        
        # Since we're using a single database approach, we don't need bind_keys
        # We can directly work with the sport object
        # bind_keys = [b.strip() for b in (sport.bind_keys or '').split(',') if b.strip()]
        # if not bind_keys:
        #     flash('No database configured for this sport.', 'danger')
        #     return render_template('create/create_team.html', form=form, selected_sport=selected_sport)

        # Simple implementation with proper error handling
        try:
            # Check if team already exists
            existing = Team.query.filter_by(name=form.name.data).first()
            if existing:
                flash('Team name already exists.', 'danger')
                return render_template('create/create_team.html', form=form, selected_sport=selected_sport, sports=all_sports)
            
            # Create the team with country field
            team = Team(
                name=form.name.data, 
                coach=form.coach.data, 
                country=form.country.data if form.country.data else None,  # Add country field
                sport_id=sport.id
            )
            db.session.add(team)
            db.session.commit()
            
            # Log the team creation
            from .audit_service import AuditService
            AuditService.log_team_creation(
                team_id=team.id,
                team_name=team.name,
                coach_name=team.coach,
                country_name=team.country,  # Add country to audit log
                sport_id=team.sport_id
            )
            
            flash(f'Team "{form.name.data}" created in {sport.name} database.', 'success')
            return redirect(url_for('main.teams'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating team: {str(e)}', 'danger')
            return render_template('create/create_team.html', form=form, selected_sport=selected_sport, sports=all_sports)

    return render_template('create/create_team.html', form=form, selected_sport=selected_sport, sports=all_sports)

@main.route('/matches')
@sport_database_required
def matches():
    # Get all matches for the selected bind, ordered by date
    # Tournament and Match already imported at top
    # Get all non-deleted tournaments
    tournaments = Tournament.query.filter_by(is_deleted=False).all()
    # Get matches only for non-deleted tournaments
    tournament_ids = [t.id for t in tournaments]
    matches = Match.query.filter(Match.tournament_id.in_(tournament_ids)).order_by(Match.date).all()
    # Check if there are any knockout matches (either stage='knockout' or stage='main_bracket') in non-deleted tournaments
    knockout_matches_exist = Match.query.filter(
        ((Match.stage == 'knockout') | (Match.stage == 'main_bracket')) & (Match.tournament_id.in_(tournament_ids))
    ).first() is not None
    # Assign sport-specific sequential match IDs
    if matches:
        MatchIdService.assign_global_sequential_match_ids()
        # Re-fetch matches with assigned IDs
        matches = Match.query.filter(Match.tournament_id.in_(tournament_ids)).order_by(Match.date).all()
    return render_template('matches/matches.html', matches=matches, knockout_matches_exist=knockout_matches_exist, tournaments=tournaments)

@main.route('/results')
@sport_database_required
def results():
    # Get only completed matches for the selected bind, ordered by date (most recent first)
    completed_matches = Match.query.filter_by(status='completed').order_by(Match.date.desc()).all()
    # Check if there are any knockout matches (either stage='knockout' or stage='main_bracket')
    knockout_matches_exist = Match.query.filter(
        (Match.stage == 'knockout') | (Match.stage == 'main_bracket')
    ).first() is not None
    # Get all non-deleted tournaments for knockout bracket links
    tournaments = Tournament.query.filter_by(is_deleted=False).all()
    # Assign sport-specific sequential match IDs
    if completed_matches:
        MatchIdService.assign_global_sequential_match_ids()
        # Re-fetch matches with assigned IDs
        completed_matches = Match.query.filter_by(status='completed').order_by(Match.date.desc()).all()
    return render_template('matches/results.html', matches=completed_matches, knockout_matches_exist=knockout_matches_exist, tournaments=tournaments)

@main.route('/match/<int:match_id>')
@sport_database_required
def match_detail(match_id):
    match = Match.query.get_or_404(match_id)
    return render_template('matches/match_detail.html', match=match)

@main.route('/match/<int:match_id>/edit', methods=['GET', 'POST'])
@login_required
@sport_database_required
def edit_match(match_id):
    """Edit an existing match - main admin only"""
    # Only main admins can edit matches
    if not current_user.can_manage_admins():
        flash('You do not have permission to edit matches.', 'danger')
        return redirect(url_for('main.match_detail', match_id=match_id))
    
    match = Match.query.get_or_404(match_id)
    teams = get_teams()
    venues = get_venues()
    
    if request.method == 'POST':
        date_str = request.form.get('date')
        location = request.form.get('location')
        home_team_id = request.form.get('home_team_id')
        away_team_id = request.form.get('away_team_id')
        venue_id = request.form.get('venue_id')
        
        # Basic validation - only require date and location
        if not all([date_str, location]):
            flash('Date and location are required!', 'danger')
            return render_template('matches/edit_match.html', match=match, teams=teams, venues=venues)
        
        # Validate that if both teams are selected, they are different
        if home_team_id and away_team_id and home_team_id == away_team_id:
            flash('Home and away teams cannot be the same!', 'danger')
            return render_template('matches/edit_match.html', match=match, teams=teams, venues=venues)
        
        try:
            date = datetime.strptime(date_str or '', '%Y-%m-%dT%H:%M')
        except ValueError:
            flash('Invalid date format!', 'danger')
            return render_template('matches/edit_match.html', match=match, teams=teams, venues=venues)
        
        # Update match details
        match.date = date
        match.location = location
        match.home_team_id = int(home_team_id) if home_team_id else None
        match.away_team_id = int(away_team_id) if away_team_id else None
        match.venue_id = int(venue_id) if venue_id else None
        
        db.session.commit()
        
        # Automatically assign sport-specific sequential match IDs
        MatchIdService.assign_global_sequential_match_ids()
        
        # Log the match update
        from .audit_service import AuditService
        AuditService.log_match_update(
            match_id=match.id,
            old_data={
                'date': match.date.isoformat() if match.date else None,
                'location': match.location,
                'home_team_id': match.home_team_id,
                'away_team_id': match.away_team_id
            },
            new_data={
                'date': date.isoformat() if date else None,
                'location': location,
                'home_team_id': int(home_team_id) if home_team_id else None,
                'away_team_id': int(away_team_id) if away_team_id else None
            }
        )
        
        flash('Match updated successfully!', 'success')
        return redirect(url_for('main.match_detail', match_id=match_id))
    
    return render_template('matches/edit_match.html', match=match, teams=teams, venues=venues)

@main.route('/create_match', methods=['GET', 'POST'])
@login_required
@sport_database_required
def create_match():
    """Schedule a new match - main admin only"""
    # Only main admins can create matches
    if not current_user.can_manage_admins():
        flash('You do not have permission to schedule matches.', 'danger')
        return redirect(url_for('main.matches'))

    teams = get_teams()
    if request.method == 'POST':
        date_str = request.form.get('date')
        location = request.form.get('location')
        home_team_id = request.form.get('home_team_id')
        away_team_id = request.form.get('away_team_id')
        # Basic validation - only require date and location
        if not all([date_str, location]):
            flash('Date and location are required!', 'danger')
            return render_template('create/create_match.html', teams=teams)
        # Validate that if both teams are selected, they are different
        if home_team_id and away_team_id and home_team_id == away_team_id:
            flash('Home and away teams cannot be the same!', 'danger')
            return render_template('create/create_match.html', teams=teams)
        try:
            date = datetime.strptime(date_str or '', '%Y-%m-%dT%H:%M')
        except ValueError:
            flash('Invalid date format!', 'danger')
            return render_template('create/create_match.html', teams=teams)
        # Get available venues for even distribution
        venues = Venue.query.filter_by(is_active=True).all()
        venue_id = None
        selected_location = location
        
        # Assign venue if available
        if venues:
            # Get venue usage counts for even distribution
            venue_usage = {}
            for venue in venues:
                current_matches = Match.query.filter_by(venue_id=venue.id).count()
                venue_usage[venue.id] = current_matches
            
            # Select venue with least current usage
            selected_venue = min(venues, key=lambda v: venue_usage[v.id])
            venue_id = selected_venue.id
            selected_location = selected_venue.name
        
        match = Match(
            date=date,
            location=selected_location,
            home_team_id=int(home_team_id) if home_team_id else None,
            away_team_id=int(away_team_id) if away_team_id else None,
            venue_id=venue_id
        )
        db.session.add(match)
        db.session.commit()
        
        # Automatically assign sport-specific sequential match IDs
        MatchIdService.assign_global_sequential_match_ids()
        
        # Log the match creation
        from .audit_service import AuditService
        AuditService.log_match_creation(
            match_id=match.id,
            home_team_id=match.home_team_id,
            away_team_id=match.away_team_id,
            date=match.date,
            location=match.location
        )
        
        flash('Match scheduled successfully!', 'success')
        return redirect(url_for('main.matches'))
    return render_template('create/create_match.html', teams=teams)


@main.route('/process_teams_excel', methods=['POST'])
@login_required
def process_teams_excel():
    """Process uploaded Excel file and add teams to appropriate databases - main admin only"""
    # Only main admins can process teams
    if not current_user.can_manage_admins():
        flash('You do not have permission to process teams.', 'danger')
        return redirect(url_for('main.index'))
    
    try:
        from werkzeug.utils import secure_filename
        import pandas as pd
        import os
        
        # Check if file was uploaded
        if 'excel_file' not in request.files:
            flash('No file selected.', 'danger')
            return redirect(url_for('main.upload_teams_excel'))
        
        file = request.files['excel_file']
        
        if file.filename == '':
            flash('No file selected.', 'danger')
            return redirect(url_for('main.upload_teams_excel'))
        
        if file and file.filename and (file.filename.endswith('.xlsx') or file.filename.endswith('.xls')):
            # Save file temporarily
            filename = secure_filename(file.filename or 'upload.xlsx')
            temp_path = os.path.join('instance', filename)
            file.save(temp_path)
            
            try:
                # Read Excel file
                df = pd.read_excel(temp_path)
                
                # Process teams by sport
                teams_added = 0
                teams_skipped = 0
                sports_processed = set()
                row_counter = 0
                
                # Expected columns: Municipality, Country, Sport, Team Name, Coach
                for index, row in df.iterrows():
                    municipality = str(row.get('Municipality', '') or '').strip()
                    country = str(row.get('Country', '') or '').strip()
                    sport_code = str(row.get('Sport', '') or '').strip()
                    team_name = str(row.get('Team Name', '') or '').strip()
                    coach_name = str(row.get('Coach', '') or '').strip()
                    
                    # Increment row counter
                    row_counter += 1
                    row_num = str(row_counter)
                    
                    # Create a more descriptive team name if municipality is provided
                    if municipality and team_name:
                        full_team_name = f"{municipality} {team_name}"
                    else:
                        full_team_name = team_name
                    
                    if not sport_code or not team_name:
                        flash('Row ' + row_num + ': Missing sport code or team name. Skipping.', 'warning')
                        teams_skipped += 1
                        continue
                    
                    # Validate sport exists (case-insensitive search)
                    sport = Sport.query.filter(Sport.code.ilike(sport_code)).first()
                    if not sport:
                        # List all available sport codes for debugging
                        all_sports = [s.code for s in Sport.query.all()]
                        flash('Row ' + row_num + ': Invalid sport code "' + sport_code + '" for team "' + full_team_name + '". Available sports: ' + ", ".join(all_sports) + '. Skipping.', 'warning')
                        teams_skipped += 1
                        continue
                    
                    try:
                        # Check if team already exists for this sport
                        existing_team = Team.query.filter_by(name=full_team_name, sport_id=sport.id).first()
                        if existing_team:
                            flash('Row ' + row_num + ': Team "' + full_team_name + '" already exists in ' + sport.name + '. Skipping.', 'warning')
                            teams_skipped += 1
                            continue
                        
                        # Create the team using SQLAlchemy ORM
                        team = Team(
                            name=full_team_name,
                            coach=coach_name if coach_name else None,
                            sport_id=sport.id
                        )
                        
                        # Set country if provided
                        if country:
                            team.country = country
                        
                        db.session.add(team)
                        db.session.flush()  # Get the team ID without committing
                        
                        teams_added += 1
                        sports_processed.add(sport.name)
                        flash('Row ' + row_num + ': Successfully added team "' + full_team_name + '" to ' + sport.name + '.', 'success')
                        
                    except Exception as e:
                        flash('Row ' + row_num + ': Error adding team "' + full_team_name + '" to ' + sport.name + ': ' + str(e), 'danger')
                        teams_skipped += 1
                        continue
                
                # Commit all changes
                db.session.commit()
                
                flash('Successfully added ' + str(teams_added) + ' teams to ' + str(len(sports_processed)) + ' sports: ' + ", ".join(sports_processed) + '. Skipped ' + str(teams_skipped) + ' rows.', 'success')
                
            except Exception as e:
                db.session.rollback()
                flash('Error processing Excel file: ' + str(e), 'danger')
            finally:
                # Clean up temporary file
                try:
                    os.remove(temp_path)
                except:
                    pass
        else:
            flash('Invalid file format. Please upload an Excel file (.xlsx or .xls).', 'danger')
            
    except Exception as e:
        flash('Error in process_teams_excel: ' + str(e), 'danger')
    
    return redirect(url_for('main.upload_teams_excel'))


# GROUP STAGE SPECIFIC ROUTES

@main.route('/upload_teams_excel')
@login_required
def upload_teams_excel():
    """Upload teams from Excel file to appropriate databases - main admin only"""
    # Only main admins can upload teams
    if not current_user.can_manage_admins():
        flash('You do not have permission to upload teams.', 'danger')
        return redirect(url_for('main.index'))
    
    # Get all sports for the form
    sports = Sport.query.order_by(Sport.name.asc()).all()
    return render_template('teams/upload_teams_excel.html', sports=sports)

@main.route('/generate_direct_knockout', methods=['POST'])
@login_required
def generate_direct_knockout():
    """Generate direct knockout tournament from team selection - main admin only"""
    # Only main admins can generate knockout tournament
    if not current_user.can_manage_admins():
        flash('You do not have permission to generate knockout tournament.', 'danger')
        return redirect(url_for('main.index'))
    
    # Check if there's already an active tournament
    existing_matches = Match.query.first()
    if existing_matches:
        flash('A tournament is already in progress. Please complete or reset the current tournament before starting a new one.', 'warning')
        return redirect(url_for('main.tournament_page'))
    
    try:
        team_ids = [int(id) for id in request.form.getlist('team_ids')]
        
        # Get teams to determine their sport
        teams = Team.query.filter(Team.id.in_(team_ids)).all()
        if not teams:
            flash('No valid teams selected for knockout tournament', 'danger')
            return redirect(url_for('main.index'))
        
        # Get the sport ID from the first team (assuming all teams are from the same sport)
        sport_id = teams[0].sport_id
        
        # Use only venues dedicated to this sport
        venues = Venue.query.filter_by(is_active=True, sport_id=sport_id).all()
        venue_ids = [venue.id for venue in venues]
        
        # If no sport-specific venues found, show appropriate message
        if not venue_ids:
            sport = Sport.query.get(sport_id)
            sport_name = sport.name if sport else 'Unknown Sport'
            flash(f'No venues found for {sport_name}. Tournament cannot be created without dedicated venues.', 'danger')
            return redirect(url_for('main.index'))
        
        if len(team_ids) < 2:
            flash('At least 2 teams are required for knockout tournament', 'danger')
            return redirect(url_for('main.index'))
        
        # Get the tournament start date from the form
        start_date_str = request.form.get('tournament_start_date')
        if start_date_str:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
        else:
            start_date = datetime.now() + timedelta(days=1)
        
        # Create a tournament first if one doesn't exist
        from .models import Tournament
        import random
        
        # Create tournament name based on sport
        sport = Sport.query.get(sport_id)
        sport_name = sport.name if sport else 'Tournament'
        
        # Check for existing tournament for this sport that is not finished or deleted
        existing_tournament = Tournament.query.filter(
            Tournament.sport_id == sport_id,
            Tournament.is_finished == False,
            Tournament.is_deleted == False,
            Tournament.status != 'cancelled',
            Tournament.status != 'completed'
        ).first()
        
        if existing_tournament:
            tournament = existing_tournament
        else:
            # Create new tournament
            end_date = start_date + timedelta(days=30)
            tournament = Tournament(
                name=f"{sport_name} Knockout Tournament {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                description=f"Direct knockout tournament for {sport_name} created on {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                sport_id=sport_id,
                start_date=start_date,
                end_date=end_date,
                status='ongoing',
                created_by_id=current_user.id
            )
            db.session.add(tournament)
            db.session.flush()  # Get the tournament ID without committing
            
            # Add teams to tournament
            for team in teams:
                tournament.teams.append(team)
            
            db.session.commit()
        
        # Clear existing knockout fixtures first
        from .services.knockout_service import KnockoutService
        Match.query.filter_by(stage='knockout').delete()
        Match.query.filter_by(stage='main_bracket').delete()
        db.session.commit()
        
        # Create knockout bracket directly from team IDs, passing the tournament_id
        result = KnockoutService.create_direct_knockout_bracket(team_ids, venue_ids=venue_ids, start_date=start_date, tournament_id=tournament.id)
        
        # Check if existing bracket was preserved
        if result.get('existing_bracket_preserved', False):
            flash(f'Existing bracket preserved! {result["matches_created"]} matches maintained.', 'info')
        else:
            flash(
                f'Knockout tournament created! {result["matches_created"]} matches generated '
                f'for {len(team_ids)} teams. {result["tournament_info"]}',
                'success'
            )
        
        # Always redirect to knockout_bracket with tournament_id
        return redirect(url_for('main.knockout_bracket', tournament_id=tournament.id))
        
    except ValueError as e:
        flash(str(e), 'danger')
        return redirect(url_for('main.index'))
    except Exception as e:
        flash(f'Error generating knockout tournament: {str(e)}', 'danger')
        return redirect(url_for('main.index'))

@main.route('/generate_knockout_stage', methods=['POST'])
@login_required
def generate_knockout_stage_route():
    """Generate knockout round from completed group stage - main admin only"""
    # Only main admins can generate knockout stage
    if not current_user.can_manage_admins():
        flash('You do not have permission to generate knockout stage.', 'danger')
        return redirect(url_for('main.group_stage_page'))
    
    try:
        teams_per_group = int(request.form.get('teams_per_group', 2))
        standings = GroupStageService.get_group_standings()
        
        fixtures_created = GroupStageService.generate_knockout_round(
            teams_per_group
        )
        
        flash(f'Successfully generated {fixtures_created} knockout matches!', 'success')
        
    except ValueError as e:
        flash(str(e), 'danger')
    except Exception as e:
        flash('Error generating knockout round: ' + str(e), 'danger')
    
    return redirect(url_for('main.group_stage_page'))

@main.route('/api/group_standings')
def api_group_standings_route():
    """API endpoint for group standings"""
    standings = GroupStageService.get_group_standings()
    return jsonify(standings)

@main.route('/api/tournament_progress')
def api_tournament_progress_route():
    """API endpoint for tournament progress"""
    progress = GroupStageService.get_tournament_progress()
    return jsonify(progress)

@main.route('/update_score/<int:match_id>', methods=['POST'])
@login_required
def update_score_route(match_id):
    """Update score for a match - accessible to all authenticated admins"""
    # All authenticated admins can update scores
    # Always use session's selected sport bind
    sport_bind = get_current_sport_bind()
    original_bind = getattr(Match, '__bind_key__', None)
    try:
        Match.__bind_key__ = sport_bind
        sport_bind = get_current_sport_bind()
        original_bind = getattr(Match, '__bind_key__', None)
        if sport_bind:
            setattr(Match, '__bind_key__', sport_bind)
        match = Match.query.get_or_404(match_id)
        match.score1 = request.form.get('score1', 0)
        match.score2 = request.form.get('score2', 0)

        # Store old scores for audit log
        old_home_score = match.home_score
        old_away_score = match.away_score

        match.home_score = request.form.get('home_score', type=int) or 0
        match.away_score = request.form.get('away_score', type=int) or 0
        match.status = 'completed'
        db.session.commit()

        # Automatically assign sequential match IDs (newest first)
        MatchIdService.assign_sequential_match_ids_newest_first()

        # Log the score update
        from .audit_service import AuditService
        AuditService.log_match_score_update(
            match_id=match_id,
            old_home_score=old_home_score,
            old_away_score=old_away_score,
            new_home_score=match.home_score,
            new_away_score=match.away_score
        )

        flash('Score updated successfully!', 'success')
        return redirect(url_for('main.match_detail', match_id=match_id))
    except Exception as e:
        db.session.rollback()
        flash(f'Error updating score: {str(e)}', 'danger')
    finally:
        if original_bind is not None:
            setattr(Match, '__bind_key__', original_bind)
        else:
            if hasattr(Match, '__bind_key__'):
                delattr(Match, '__bind_key__')
    return redirect(url_for('main.tournament_page'))

@main.route('/add_player/<int:team_id>', methods=['POST'])
@login_required
def add_player_route(team_id):
    """Add a player to a team - main admin only"""
    # Only main admins can add players
    if not current_user.can_manage_admins():
        flash('You do not have permission to add players.', 'danger')
        return redirect(url_for('main.team_detail', team_id=team_id))
    
    # Always use session's selected sport bind
    sport_bind = get_current_sport_bind()
    original_team_bind = getattr(Team, '__bind_key__', None)
    original_player_bind = getattr(Player, '__bind_key__', None)
    try:
        if sport_bind:
            setattr(Team, '__bind_key__', sport_bind)
            setattr(Player, '__bind_key__', sport_bind)
        team = Team.query.get_or_404(team_id)
        name = request.form.get('name')
        position = request.form.get('position')
        number = request.form.get('number')
        if not name:
            flash('Player name is required!', 'danger')
            return redirect(url_for('main.team_detail', team_id=team_id))
        player = Player(
            name=name,
            position=position,
            number=int(number) if number else None,
            team_id=team_id
        )
        db.session.add(player)
        db.session.commit()

        # Log the player addition
        from .audit_service import AuditService
        AuditService.log_player_addition(
            player_id=player.id,
            player_name=player.name,
            team_id=team_id
        )
        
        flash('Player added successfully!', 'success')
        return redirect(url_for('main.team_detail', team_id=team_id))
    except Exception as e:
        flash(f'Error adding player: {str(e)}', 'danger')
    finally:
        if original_team_bind is not None:
            setattr(Team, '__bind_key__', original_team_bind)
        else:
            if hasattr(Team, '__bind_key__'):
                delattr(Team, '__bind_key__')
        if original_player_bind is not None:
            setattr(Player, '__bind_key__', original_player_bind)
        else:
            if hasattr(Player, '__bind_key__'):
                delattr(Player, '__bind_key__')
    return redirect(url_for('main.team_detail', team_id=team_id))

@main.route('/events_management')
@login_required
def events_management():
    """Events management page for excluded sports - main admin only"""
    # Only main admins can access events management page
    if not current_user.can_manage_admins():
        flash('You do not have permission to access the events management page.', 'danger')
        return redirect(url_for('main.index'))
    
    # Get all teams with their sport information
    teams = Team.query.join(Sport).all()
    
    # Get only the excluded sports
    excluded_sports = Sport.query.filter(Sport.code.in_(TournamentService.EXCLUDED_SPORTS)).order_by(Sport.name).all()
    excluded_sport_ids = [sport.id for sport in excluded_sports]
    
    # Filter teams to only show those from excluded sports
    excluded_teams = [team for team in teams if team.sport.code in TournamentService.EXCLUDED_SPORTS]
    
    # Get active venues dedicated to these excluded sports only
    venues = Venue.query.join(Venue.sports).filter(
        Venue.is_active == True, 
        Sport.id.in_(excluded_sport_ids)
    ).order_by(Venue.name).all()
    
    # Get existing events (using tournaments table for now, but we'll create a separate events table)
    existing_events = Tournament.query.filter(Tournament.sport_id.in_(excluded_sport_ids)).all()
    
    # Format the data for the template
    event_data = []
    for event in existing_events:
        teams_count = len(event.teams)
        matches_count = len(event.matches)
        event_data.append({
            'event': event,
            'teams_count': teams_count,
            'matches_count': matches_count
        })
    
    return render_template('events/events_management.html', 
                          teams=excluded_teams, 
                          venues=venues, 
                          existing_events=event_data, 
                          sports=excluded_sports)

@main.route('/create_event', methods=['POST'])
@login_required
def create_event():
    """Create a new event for excluded sports - main admin only"""
    # Only main admins can create events
    if not current_user.can_manage_admins():
        flash('You do not have permission to create events.', 'danger')
        return redirect(url_for('main.events_management'))
    
    try:
        # Get form data
        event_name = request.form.get('event_name')
        event_description = request.form.get('event_description')
        event_date_str = request.form.get('event_date')
        event_time_str = request.form.get('event_time')
        event_location = request.form.get('event_location')
        team_ids = [int(id) for id in request.form.getlist('team_ids')]
        
        # Validate required fields
        if not event_name or not event_date_str:
            flash('Event name and date are required.', 'danger')
            return redirect(url_for('main.events_management'))
        
        # Parse date and time
        from datetime import datetime, time
        event_date = datetime.strptime(event_date_str, '%Y-%m-%d')
        event_time = datetime.strptime(event_time_str, '%H:%M').time() if event_time_str else None
        
        # Combine date and time if time is provided
        if event_time:
            event_datetime = datetime.combine(event_date, event_time)
        else:
            event_datetime = event_date
        # ... (rest of the function logic)
        
        # Get teams to determine the sport (assuming all teams are from the same sport)
        teams = Team.query.filter(Team.id.in_(team_ids)).all()
        if not teams:
            flash('No valid teams selected for event.', 'danger')
            return redirect(url_for('main.events_management'))
        
        # Get sport from first team (assuming all teams are from same sport)
        sport_id = teams[0].sport_id
        
        # Create the event using the new Event model
        event = Event(
            name=event_name,
            description=event_description,
            sport_id=sport_id,
            date=event_datetime,
            time=event_time,
            location=event_location,
            created_by_id=current_user.id
        )
        db.session.add(event)
        db.session.flush()  # Get the event ID without committing
        
        # For now, we'll also create a tournament record for compatibility with existing code
        # In the future, we can remove this once all code is updated to use the Event model
        from .models import Tournament
        sport = Sport.query.get(sport_id)
        sport_name = sport.name if sport else 'Event'
        
        tournament = Tournament(
            name=event_name,
            description=event_description,
            sport_id=sport_id,
            start_date=event_datetime,
            status='planning',
            created_by_id=current_user.id
        )
        db.session.add(tournament)
        db.session.flush()  # Get the tournament ID without committing
        
        # Add teams to tournament (for compatibility)
        for team in teams:
            tournament.teams.append(team)
        
        db.session.commit()
        
        flash(f'Successfully created event "{event_name}"!', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error creating event: {str(e)}', 'danger')
    
    return redirect(url_for('main.events_management'))

@main.route('/tournament')
@login_required
def tournament_page():
    """Tournament generation page - main admin only"""
    if not current_user.can_manage_admins():
        flash('You do not have permission to access the tournament page.', 'danger')
        return redirect(url_for('main.index'))
    
    # Get all teams with their sport information
    teams = Team.query.join(Sport).all()
    
    # Get all sports to determine which venues to show, excluding specified sports
    excluded_sports = [
        '10km_road_running', '21km_road_running', 'aerobathon', '5km_fun_walk',
        'tug_of_war', 'athletics_100m_(m)', 'athletics_100m(f)', 'hiking',
        'relay', 'fishing', 'golf', 'cycling'
    ]
    
    sports = Sport.query.filter(~Sport.code.in_(excluded_sports)).order_by(Sport.name).all()
    sport_ids = [sport.id for sport in sports]
    
    # Get active venues dedicated to these sports only using the many-to-many relationship
    venues = Venue.query.join(Venue.sports).filter(
        Venue.is_active == True, 
        Sport.id.in_(sport_ids)
    ).order_by(Venue.name).all()
    
    # Get existing tournaments with additional information
    # Tournament already imported at top
    existing_tournaments = Tournament.query.all()
    
    # Format the data for the template
    tournament_data = []
    for tournament in existing_tournaments:
        teams_count = len(tournament.teams)
        matches_count = len(tournament.matches)
        tournament_data.append({
            'tournament': tournament,
            'teams_count': teams_count,
            'matches_count': matches_count
        })
    return render_template('tournament/tournament.html', teams=teams, venues=venues, existing_tournaments=tournament_data, sports=sports)

@main.route('/events')
@login_required
def events_page_get():
    """Events management page - main admin only"""
    # Only main admins can access the events page
    if not current_user.can_manage_admins():
        flash('You do not have permission to access the events page.', 'danger')
        return redirect(url_for('main.index'))
    
    # Get all teams with their sport information
    teams = Team.query.join(Sport).all()
    
    # Get all sports to determine which venues to show, excluding specified sports
    excluded_sports = [
        '10km_road_running', '21km_road_running', 'aerobathon', '5km_fun_walk',
        'tug_of_war', 'athletics_100m_(m)', 'athletics_100m(f)', 'hiking',
        'relay', 'fishing', 'golf', 'cycling'
    ]
    
    sports = Sport.query.filter(~Sport.code.in_(excluded_sports)).order_by(Sport.name).all()
    sport_ids = [sport.id for sport in sports]
    
    # Get active venues dedicated to these sports only using the many-to-many relationship
    venues = Venue.query.join(Venue.sports).filter(
        Venue.is_active == True, 
        Sport.id.in_(sport_ids)
    ).order_by(Venue.name).all()
    
    # Get existing tournaments with additional information
    # Tournament already imported at top
    existing_tournaments = Tournament.query.all()
    
    # Format the data for the template
    tournament_data = []
    for tournament in existing_tournaments:
        teams_count = len(tournament.teams)
        matches_count = len(tournament.matches)
        tournament_data.append({
            'tournament': tournament,
            'teams_count': teams_count,
            'matches_count': matches_count
        })
    
    # Pass all teams and sports (no filtering)
    return render_template('tournament/events.html', teams=teams, venues=venues, existing_tournaments=tournament_data, sports=sports)

@main.route('/generate_tournaments_by_sport', methods=['POST'])
@login_required
def generate_tournaments_by_sport():
    """Generate separate tournaments for each sport - main admin only"""
    # Only main admins can generate tournaments
    if not current_user.can_manage_admins():
        flash('You do not have permission to generate tournaments.', 'danger')
        return redirect(url_for('main.tournament_page'))
    
    try:
        # Import TournamentService to access EXCLUDED_SPORTS
        from .services.tournament_service import TournamentService
        
        # Get selected team IDs from the form
        team_ids = [int(id) for id in request.form.getlist('team_ids')]
        
        # If no teams selected, show error
        if not team_ids:
            flash('Please select at least one team.', 'danger')
            return redirect(url_for('main.tournament_page'))
        
        # Get teams to determine their sports
        teams = Team.query.filter(Team.id.in_(team_ids)).all()
        if not teams:
            flash('No valid teams selected for tournament', 'danger')
            return redirect(url_for('main.tournament_page'))
        
        # Filter out teams from excluded sports
        valid_teams = [team for team in teams if team.sport.code not in TournamentService.EXCLUDED_SPORTS]
        
        # If no valid teams remain after filtering, show appropriate message
        if not valid_teams:
            flash('No valid teams selected. The selected teams are from sports that do not support tournament generation.', 'warning')
            return redirect(url_for('main.tournament_page'))
        
        # If some teams were filtered out, show a warning message
        if len(valid_teams) < len(teams):
            excluded_teams = [team for team in teams if team.sport.code in TournamentService.EXCLUDED_SPORTS]
            excluded_sport_names = list(set([team.sport.name for team in excluded_teams]))
            flash(f'Some teams were excluded as they belong to sports that do not support tournament generation: {", ".join(excluded_sport_names)}. Generating tournaments for remaining teams only.', 'warning')
        
        # Use only valid team IDs for tournament generation
        valid_team_ids = [team.id for team in valid_teams]
        
        # Get sport IDs from the valid teams
        sport_ids = list(set(team.sport_id for team in valid_teams))
        
        # Get the sport ID from the first valid team (assuming all teams are from the same sport)
        sport_id = valid_teams[0].sport_id
        
        # Get active venues dedicated to this sport only using the many-to-many relationship
        venues = Venue.query.join(Venue.sports).filter(
            Venue.is_active == True,
            Sport.id == sport_id
        ).all()
        venue_ids = [venue.id for venue in venues]
        
        # If no sport-specific venues found, show appropriate message
        if not venue_ids and venues:
            # Get sport names for better error message
            sports = Sport.query.filter(Sport.id.in_(sport_ids)).all()
            sport_names = [sport.name for sport in sports]
            flash(f'No venues found for sports: {", ".join(sport_names)}. Tournament cannot be created without dedicated venues.', 'danger')
            return redirect(url_for('main.tournament_page'))
        
        # Use the new tournament service to generate separate tournaments for each sport
        from .services.tournament_service import TournamentService
        result = TournamentService.generate_tournaments_for_sports(
            team_ids=valid_team_ids,
            venue_ids=venue_ids,
            created_by_id=current_user.id
        )
        
        if result['tournaments_created'] > 0:
            flash(f'Successfully created {result["tournaments_created"]} tournament(s) with {result["total_fixtures"]} matches!', 'success')
        else:
            flash('No tournament was created. Make sure you have selected at least 2 teams for the sport.', 'warning')
    except Exception as e:
        flash(f'Error generating tournament: {str(e)}', 'danger')
    
    return redirect(url_for('main.tournament_page'))

@main.route('/generate_simple_round_robin', methods=['POST'])
@login_required
def generate_simple_round_robin():
    """Generate simple round robin tournament - main admin only"""
    # Only main admins can generate round robin
    if not current_user.can_manage_admins():
        flash('You do not have permission to generate round robin fixtures.', 'danger')
        return redirect(url_for('main.tournament_page'))
    
    try:
        # Import TournamentService to access EXCLUDED_SPORTS
        from .services.tournament_service import TournamentService
        
        # Get selected team IDs from the form
        team_ids = [int(id) for id in request.form.getlist('team_ids')]
        
        # If no teams selected, show error
        if not team_ids:
            flash('Please select at least one team.', 'danger')
            return redirect(url_for('main.tournament_page'))
        
        # Validate minimum number of teams for group stage
        if len(team_ids) < 6:
            flash('Group stage requires at least 6 teams.', 'danger')
            return redirect(url_for('main.tournament_page'))
        
        # Get teams to determine their sport
        teams = Team.query.filter(Team.id.in_(team_ids)).all()
        if not teams:
            flash('No valid teams selected for tournament', 'danger')
            return redirect(url_for('main.tournament_page'))
        
        # Filter out teams from excluded sports
        valid_teams = [team for team in teams if team.sport.code not in TournamentService.EXCLUDED_SPORTS]
        
        # If no valid teams remain after filtering, show appropriate message
        if not valid_teams:
            flash('No valid teams selected. The selected teams are from sports that do not support tournament generation.', 'warning')
            return redirect(url_for('main.tournament_page'))
        
        # If some teams were filtered out, show a warning message
        if len(valid_teams) < len(teams):
            excluded_teams = [team for team in teams if team.sport.code in TournamentService.EXCLUDED_SPORTS]
            excluded_sport_names = list(set([team.sport.name for team in excluded_teams]))
            flash(f'Some teams were excluded as they belong to sports that do not support tournament generation: {", ".join(excluded_sport_names)}. Generating tournaments for remaining teams only.', 'warning')
        
        # Use only valid team IDs for tournament generation
        valid_team_ids = [team.id for team in valid_teams]
        
        # Get the sport ID from the first valid team (assuming all teams are from the same sport)
        sport_id = valid_teams[0].sport_id
        
        # Get active venues dedicated to this sport only using the many-to-many relationship
        venues = Venue.query.join(Venue.sports).filter(
            Venue.is_active == True,
            Sport.id == sport_id
        ).all()
        venue_ids = [venue.id for venue in venues]
        
        # If no sport-specific venues found, show appropriate message
        if not venue_ids:
            sport = Sport.query.get(sport_id)
            sport_name = sport.name if sport else 'Unknown Sport'
            flash(f'No venues found for {sport_name}. Tournament cannot be created without dedicated venues.', 'danger')
            return redirect(url_for('main.tournament_page'))
        
        # Create a tournament first if one doesn't exist
        from .models import Tournament
        import random
        
        # Create tournament name based on sport
        sport = Sport.query.get(sport_id)
        sport_name = sport.name if sport else 'Tournament'
        
        # Check for existing tournament for this sport that is not finished or deleted
        existing_tournament = Tournament.query.filter(
            Tournament.sport_id == sport_id,
            Tournament.is_finished == False,
            Tournament.is_deleted == False,
            Tournament.status != 'cancelled',
            Tournament.status != 'completed'
        ).first()
        
        if existing_tournament:
            tournament = existing_tournament
        else:
            # Create new tournament without date information
            tournament = Tournament(
                name=f"{sport_name} Group Stage Tournament",
                description=f"Group stage tournament for {sport_name}",
                sport_id=sport_id,
                status='ongoing',
                created_by_id=current_user.id
            )
            db.session.add(tournament)
            db.session.flush()  # Get the tournament ID without committing
            
            # Add teams to tournament
            for team in valid_teams:
                tournament.teams.append(team)
            
            db.session.commit()
        
        # Use the group stage service to generate the tournament
        from .group_stage_service import GroupStageService
        # Get the sport code for specific sports handling
        sport_code = sport.code if hasattr(sport, 'code') else sport.name.lower()
        result = GroupStageService.generate_group_stage(
            team_ids=valid_team_ids,
            venue_ids=venue_ids,
            sport_code=sport_code,
            tournament_id=tournament.id
        )
        
        flash(f'Successfully generated group stage tournament with {result["fixtures_created"]} matches!', 'success')
            
    except ValueError as e:
        flash(str(e), 'danger')
    except Exception as e:
        flash('Error generating group stage tournament: ' + str(e), 'danger')
    
    return redirect(url_for('main.tournament_page'))

@main.route('/simple_player_form/<team_id>', methods=['POST'])
@login_required
def simple_player_form(team_id):
    """Simple form for adding a new player"""
    if not current_user.can_manage_players(team_id):
        flash('You do not have permission to add a new player!', 'danger')
        return redirect(url_for('main.team_detail', team_id=team_id))
    
    original_team_bind = None
    original_player_bind = None
    try:
        original_team_bind = getattr(Team, '__bind_key__', None)
        original_player_bind = getattr(Player, '__bind_key__', None)
        setattr(Team, '__bind_key__', current_user.db.bind_key)
        setattr(Player, '__bind_key__', current_user.db.bind_key)

        name = request.form.get('name')
        position = request.form.get('position')
        number = request.form.get('number')
        if not name:
            flash('Player name is required!', 'danger')
            return redirect(url_for('main.team_detail', team_id=team_id))
        player = Player(
            name=name,
            position=position,
            number=int(number) if number else None,
            team_id=team_id
        )
        db.session.add(player)
        db.session.commit()
        flash('Player added successfully!', 'success')
        return redirect(url_for('main.team_detail', team_id=team_id))
    finally:
        if original_team_bind is not None:
            setattr(Team, '__bind_key__', original_team_bind)
        else:
            if hasattr(Team, '__bind_key__'):
                delattr(Team, '__bind_key__')
        if original_player_bind is not None:
            setattr(Player, '__bind_key__', original_player_bind)
        else:
            if hasattr(Player, '__bind_key__'):
                delattr(Player, '__bind_key__')

# SIMPLE MATCH GENERATION ROUTES (for backward compatibility)
@main.route('/generate_simple_fixtures', methods=['POST'])
@login_required
def generate_simple_fixtures():
    """Generate simple random fixtures - main admin only"""
    # Only main admins can generate fixtures

    if not current_user.can_manage_admins():
        flash('You do not have permission to generate fixtures.', 'danger')
        return redirect(url_for('main.matches'))
    
    try:
        fixtures_created = MatchService.generate_knockout_fixtures(team_ids=[team.id for team in Team.query.all()])
        flash(f'Successfully generated {fixtures_created} fixtures!', 'success')
    except ValueError as e:
        flash(str(e), 'danger')
    except Exception as e:
        flash('Error generating fixtures: ' + str(e), 'danger')
    
    return redirect(url_for('main.matches'))

@main.route('/clear_fixtures', methods=['POST'])
@login_required
def clear_fixtures():
    """Clear all fixtures - main admin only"""
    # Only main admins can clear fixtures
    if not current_user.can_manage_admins():
        flash('You do not have permission to clear fixtures.', 'danger')
        return redirect(url_for('main.matches'))
    
    try:
        Match.query.delete()
        db.session.commit()
        flash('All fixtures have been cleared.', 'success')
    except Exception as e:
        flash('Error clearing fixtures: ' + str(e), 'danger')
    
    return redirect(url_for('main.matches'))


@main.route('/finish_tournament/<int:tournament_id>', methods=['POST'])
@login_required
def finish_tournament(tournament_id):
    """Mark a tournament as finished - main admin only"""
    # Only main admins can finish tournaments
    if not current_user.can_manage_admins():
        flash('You do not have permission to finish tournaments.', 'danger')
        return redirect(url_for('main.group_matches'))
    
    try:
        from .models import Tournament
        tournament = Tournament.query.get_or_404(tournament_id)
        tournament.is_finished = True
        tournament.status = 'completed'
        db.session.commit()
        
        # Log the tournament finish
        from .audit_service import AuditService
        AuditService.log_tournament_finish(
            tournament_id=tournament_id,
            name=tournament.name
        )
        
        flash(f'Tournament "{tournament.name}" has been marked as finished.', 'success')
    except Exception as e:
        flash('Error finishing tournament: ' + str(e), 'danger')
    
    return redirect(url_for('main.group_matches'))

@main.route('/delete_tournament/<int:tournament_id>', methods=['POST'])
@login_required
def delete_tournament(tournament_id):
    """Delete a tournament (soft delete) - main admin only"""
    # Only main admins can delete tournaments
    if not current_user.can_manage_admins():
        flash('You do not have permission to delete tournaments.', 'danger')
        return redirect(url_for('main.group_matches'))
    
    try:
        from .models import Tournament
        tournament = Tournament.query.get_or_404(tournament_id)
        
        # Store tournament name for audit log before deletion
        tournament_name = tournament.name
        
        tournament.is_deleted = True
        tournament.status = 'cancelled'
        db.session.commit()
        
        # Log the tournament deletion
        from .audit_service import AuditService
        AuditService.log_tournament_deletion(
            tournament_id=tournament_id,
            name=tournament_name
        )
        
        flash(f'Tournament "{tournament_name}" has been deleted.', 'success')
    except Exception as e:
        flash('Error deleting tournament: ' + str(e), 'danger')
    
    return redirect(url_for('main.group_matches'))

@main.route('/reset_tournament', methods=['POST'])
@login_required
def reset_tournament():
    """Completely reset all tournaments and matches - main admin only"""
    # Only main admins can reset tournaments
    if not current_user.can_manage_admins():
        flash('You do not have permission to reset tournaments.', 'danger')
        return redirect(url_for('main.tournament_management'))
    
    try:
        # Use the tournament service to clear all tournaments and matches
        result = TournamentService.clear_all_tournaments_and_matches()
        
        # Log the tournament reset
        from .audit_service import AuditService
        AuditService.log_tournament_reset()
        
        flash(f'Complete reset successful! Deleted {result["matches_deleted"]} matches and {result["tournaments_deleted"]} tournaments.', 'success')
    except Exception as e:
        # Handle the specific "transaction is already begun" error
        if 'transaction is already begun' in str(e).lower():
            db.session.rollback()
            flash('Error resetting tournament: A transaction is already begun on this Session. Please try again.', 'danger')
        else:
            flash('Error resetting tournament: ' + str(e), 'danger')
    
    return redirect(url_for('main.tournament_management'))

@main.route('/test_tournament_generator')
@login_required
def test_tournament_generator():
    """Test tournament generator page - main admin only"""
    # Only main admins can access test tournament generator
    if not current_user.can_manage_admins():
        flash('You do not have permission to access the test tournament generator.', 'danger')
        return redirect(url_for('main.index'))
    
    # Get all sports
    sports = Sport.query.order_by(Sport.name).all()
    return render_template('test/test.html', sports=sports)

@main.route('/assign_venues_to_matches', methods=['POST'])
@login_required
@sport_database_required
def assign_venues_to_matches():
    """Assign venues to all scheduled matches that don't have venues assigned yet"""
    # Only main admins can assign venues
    if not current_user.can_manage_admins():
        flash('You do not have permission to assign venues to matches.', 'danger')
        return redirect(url_for('main.matches'))
    
    try:
        # Get all scheduled matches without venues
        matches_without_venues = Match.query.filter(
            Match.status == 'scheduled',
            Match.venue_id.is_(None)
        ).all()
        
        if not matches_without_venues:
            flash('No matches found that need venue assignment.', 'info')
            return redirect(url_for('main.matches'))
        
        # Use the improved venue assignment from MatchService
        from .match_service import MatchService
        assigned_count = MatchService.assign_venues_to_matches(matches_without_venues)
        
        if assigned_count > 0:
            flash(f'Successfully assigned venues to {assigned_count} matches.', 'success')
        else:
            flash('No venues could be assigned to matches.', 'warning')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error assigning venues to matches: {str(e)}', 'danger')
    
    return redirect(url_for('main.matches'))

@main.route('/assign_venue_specific_match_numbers', methods=['POST'])
@login_required
@sport_database_required
def assign_venue_specific_match_numbers():
    """Assign venue-specific match numbers to all matches with venues - main admin only"""
    # Only main admins can assign venue-specific match numbers
    if not current_user.can_manage_admins():
        flash('You do not have permission to assign venue-specific match numbers.', 'danger')
        return redirect(url_for('main.matches'))
    
    try:
        # Import the MatchIdService
        from .match_id_service import MatchIdService
        
        # Assign venue-specific match numbers
        count = MatchIdService.assign_venue_specific_match_numbers()
        flash(f'Successfully assigned venue-specific match numbers to {count} matches.', 'success')
    except Exception as e:
        flash(f'Error assigning venue-specific match numbers: {str(e)}', 'danger')
    
    return redirect(url_for('main.matches'))

    # Get existing test tournaments with additional information
    # Tournament already imported at top
    # Get existing test tournaments with additional information
    # Tournament already imported at top
    existing_tournaments = Tournament.query.all()
    
    # Format the data for the template
    tournament_data = []
    for tournament in existing_tournaments:
        teams_count = len(tournament.teams)
        matches_count = len(tournament.matches)
        tournament_data.append({
            'tournament': tournament,
            'teams_count': teams_count,
            'matches_count': matches_count
        })
    
    from datetime import datetime, timedelta
    today = datetime.now()
    
    return render_template('test/test.html', 
                         sports=sports, 
                         existing_tournaments=tournament_data,
                         today=today,
                         timedelta=timedelta)

@main.route('/generate_test_tournament', methods=['POST'])
@login_required
def generate_test_tournament():
    """Generate a test tournament for a selected sport - main admin only"""
    # Only main admins can generate test tournaments
    if not current_user.can_manage_admins():
        flash('You do not have permission to generate test tournaments.', 'danger')
        return redirect(url_for('main.index'))
    
    try:
        sport_id = int(request.form.get('sport_id', 0))
        start_date_str = request.form.get('start_date')
        
        # Validate input
        if not sport_id:
            flash('Please select a sport.', 'danger')
            return redirect(url_for('main.group_matches'))
        
        # Parse start date
        from datetime import datetime, timedelta
        if start_date_str:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
        else:
            start_date = datetime.now() + timedelta(days=1)
        
        # Get the sport
        sport = Sport.query.get_or_404(sport_id)
        
        # Import Team model
        from .models import Team
        
        # Get all teams for this sport - ensure they actually belong to this sport
        teams = Team.query.filter_by(sport_id=sport_id).all()
        
        # Double-check that teams actually belong to this sport
        verified_teams = [team for team in teams if team.sport_id == sport_id]
        
        if len(verified_teams) < 2:
            flash(f'Need at least 2 teams for {sport.name} to generate a tournament.', 'danger')
            return redirect(url_for('main.group_matches'))
        
        # Get active venues for this sport only
        venues = Venue.query.filter_by(is_active=True, sport_id=sport_id).all()
        venue_ids = [venue.id for venue in venues] if venues else []
        
        # Get team IDs for the teams in this sport
        team_ids = [team.id for team in verified_teams]
        
        # Use the new tournament service to generate separate tournaments for each sport
        from .services.tournament_service import TournamentService
        result = TournamentService.generate_tournaments_for_sports(
            team_ids=team_ids,
            venue_ids=venue_ids,
            start_date=start_date,
            created_by_id=current_user.id
        )
        
        if result['tournaments_created'] > 0:
            flash(f'Successfully created {result["tournaments_created"]} test tournament with {result["total_fixtures"]} matches!', 'success')
        else:
            # Check if it's because tournaments already exist for the selected sports
            # Tournament already imported at top
            # Get sports for the selected teams
            selected_teams = Team.query.filter(Team.id.in_(team_ids)).all()
            sport_ids = list(set(team.sport_id for team in selected_teams))
            
            existing_tournaments = Tournament.query.filter(
                Tournament.sport_id.in_(sport_ids),
                Tournament.is_finished == False,
                Tournament.is_deleted == False,
                Tournament.status != 'cancelled',
                Tournament.status != 'completed'
            ).all()
            
            if existing_tournaments:
                flash('Tournaments already exist for the selected sports.', 'danger')
            else:
                flash('No teams or venues found for the selected sports.', 'danger')
    except Exception as e:
        flash(f'Error generating test tournament: {str(e)}', 'danger')
    
    return redirect(url_for('main.group_matches'))


@main.route('/swap_teams_between_groups', methods=['POST'])
@login_required
def swap_teams_between_groups():
    """Swap two teams between their groups - main admin only"""
    # Only main admins can swap teams between groups
    if not current_user.can_manage_admins():
        flash('You do not have permission to swap teams between groups.', 'danger')
        return redirect(url_for('main.group_matches'))
    
    try:
        # Get form data
        team1_id = request.form.get('team1_id', type=int)
        team2_id = request.form.get('team2_id', type=int)
        tournament_id = request.form.get('tournament_id', type=int)
        
        # Validate input
        if not team1_id or not team2_id:
            flash('Both teams must be selected for swapping.', 'danger')
            return redirect(url_for('main.group_matches'))
        
        if team1_id == team2_id:
            flash('Cannot swap a team with itself.', 'danger')
            return redirect(url_for('main.group_matches'))
        
        # Use the group stage service to perform the swap
        from .group_stage_service import GroupStageService
        result = GroupStageService.swap_teams_between_groups(team1_id, team2_id, tournament_id)
        
        if result['success']:
            flash(result['message'], 'success')
        else:
            flash(result['message'], 'danger')
            
    except Exception as e:
        flash(f'Error swapping teams: {str(e)}', 'danger')
    
    return redirect(url_for('main.group_matches'))


@main.route('/add_team_to_specific_group', methods=['POST'])
@login_required
def add_team_to_specific_group():
    """Add a specific team to a group within a tournament - main admin only"""
    # Only main admins can add teams to specific groups
    if not current_user.can_manage_admins():
        flash('You do not have permission to add teams to groups.', 'danger')
        return redirect(url_for('main.group_matches'))
    
    try:
        # Get form data
        team_id = request.form.get('team_id', type=int)
        tournament_id = request.form.get('tournament_id', type=int)
        group_name = request.form.get('group_name', type=str)
        
        # Validate input
        if not team_id or not tournament_id or not group_name:
            flash('Team, tournament, and group name must be specified.', 'danger')
            return redirect(url_for('main.group_matches'))
        
        # Get the team and tournament
        team = Team.query.get(team_id)
        tournament = Tournament.query.get(tournament_id)
        
        if not team or not tournament:
            flash('Team or tournament not found.', 'danger')
            return redirect(url_for('main.group_matches'))
        
        # Check if team is already in this tournament
        if team in tournament.teams:
            flash(f'Team "{team.name}" is already in tournament "{tournament.name}".', 'warning')
            return redirect(url_for('main.group_matches'))
        
        # Add team to tournament
        tournament.teams.append(team)
        db.session.commit()
        
        # Create or update matches for this team in the specified group
        from .group_stage_service import GroupStageService
        result = GroupStageService.add_team_to_group(team_id, tournament_id, group_name)
        
        if result['success']:
            flash(f'Successfully added team "{team.name}" to group "{group_name}" in tournament "{tournament.name}".', 'success')
        else:
            flash(f'Error adding team to group: {result["message"]}', 'danger')
            
    except Exception as e:
        db.session.rollback()
        flash(f'Error adding team to group: {str(e)}', 'danger')
    
    return redirect(url_for('main.group_matches'))

@main.route('/generate_specific_sports_tournaments', methods=['POST'])
@login_required
def generate_specific_sports_tournaments():
    """Generate tournaments for specific sports (Netball, Soccer, Snooker, Snooker Doubles) with all teams - main admin only"""
    # Only main admins can generate tournaments
    if not current_user.can_manage_admins():
        flash('You do not have permission to generate tournaments.', 'danger')
        return redirect(url_for('main.tournament_page'))
    
    try:
        # Get the specific sports by their codes
        netball_sport = Sport.query.filter_by(code='netball').first()
        soccer_sport = Sport.query.filter_by(code='soccer').first()
        snooker_sport = Sport.query.filter_by(code='snooker').first()
        snooker_doubles_sport = Sport.query.filter_by(code='snooker_doubles').first()
        
        specific_sports = [netball_sport, soccer_sport, snooker_sport, snooker_doubles_sport]
        sport_names = ['Netball', 'Soccer', 'Snooker', 'Snooker (Doubles)']
        
        # Check if all sports exist
        missing_sports = []
        for i, sport in enumerate(specific_sports):
            if not sport:
                missing_sports.append(sport_names[i])
        
        if missing_sports:
            flash(f'Cannot find sports: {", ".join(missing_sports)}. Please make sure these sports exist in the database.', 'danger')
            return redirect(url_for('main.tournament_page'))
        
        # Get start date (tomorrow)
        from datetime import datetime, timedelta
        start_date = datetime.now() + timedelta(days=1)
        
        # Get all teams for these specific sports
        sport_team_ids = []
        all_teams = []
        for sport in specific_sports:
            teams = Team.query.filter_by(sport_id=sport.id).all()
            sport_team_ids.extend([team.id for team in teams])
            all_teams.extend(teams)
        
        # If no teams found for these sports
        if not sport_team_ids:
            flash('No teams found for Netball, Soccer, Snooker, or Snooker (Doubles). Please add teams to these sports first.', 'warning')
            return redirect(url_for('main.tournament_page'))
        
        # Get the sport ID from the first team (assuming all teams are from the same sport)
        sport_id = all_teams[0].sport_id
        
        # Get active venues dedicated to this sport only using the many-to-many relationship
        venues = Venue.query.join(Venue.sports).filter(
            Venue.is_active == True,
            Sport.id == sport_id
        ).all()
        venue_ids = [venue.id for venue in venues]
        
        # Define sport_ids for use in the existing tournaments check
        sport_ids = [sport.id for sport in specific_sports if sport]
        
        # If no sport-specific venues found, show appropriate message
        if not venue_ids and venues:
            flash(f'No venues found for sports: {", ".join(sport_names)}. Tournament cannot be created without dedicated venues.', 'danger')
            return redirect(url_for('main.tournament_page'))
        
        # Use the tournament service to generate separate tournaments for each sport
        from .services.tournament_service import TournamentService
        result = TournamentService.generate_tournaments_for_sports(
            team_ids=sport_team_ids,
            venue_ids=venue_ids,
            start_date=start_date,
            created_by_id=current_user.id
        )
        
        if result['tournaments_created'] > 0:
            flash(f'Successfully created {result["tournaments_created"]} tournaments for {", ".join(sport_names)} with {result["total_fixtures"]} matches!', 'success')
        else:
            # Check if it's because tournaments already exist for the selected sports
            existing_tournaments = Tournament.query.filter(
                Tournament.sport_id.in_(sport_ids),
                Tournament.is_finished == False,
                Tournament.is_deleted == False,
                Tournament.status != 'cancelled',
                Tournament.status != 'completed'
            ).all()
            
            if existing_tournaments:
                tournament_info = []
                for tournament in existing_tournaments:
                    tournament_info.append(f"{tournament.name} ({tournament.sport.name})")
                flash(f'Could not create tournaments. Active tournament(s) already exist: {", ".join(tournament_info)}. Please finish or delete them first.', 'warning')
            else:
                flash('No tournaments were created. Make sure you have at least 2 teams for each sport.', 'warning')
                
    except Exception as e:
        flash(f'Error generating tournaments: {str(e)}', 'danger')
    
    return redirect(url_for('main.group_matches'))

@main.route('/generate_four_group_sports_tournaments', methods=['POST'])
@login_required
def generate_four_group_sports_tournaments():
    """Generate tournaments for soccer 40+, netball 40+, volleyball, darts and all table tennis codes with all teams - main admin only"""
    # Only main admins can generate tournaments
    if not current_user.can_manage_admins():
        flash('You do not have permission to generate tournaments.', 'danger')
        return redirect(url_for('main.tournament_page'))
    
    try:
        # Get the specific sports by their codes
        soccer_sport = Sport.query.filter_by(code='soccer').first()
        netball_sport = Sport.query.filter_by(code='netball').first()
        volleyball_sport = Sport.query.filter_by(code='volleyball').first()
        darts_sport = Sport.query.filter_by(code='darts').first()
        table_tennis_males_sport = Sport.query.filter_by(code='table_tennis_males').first()
        table_tennis_females_sport = Sport.query.filter_by(code='table_tennis_females').first()
        table_tennis_mixed_sport = Sport.query.filter_by(code='table_tennis_mixed').first()
        
        specific_sports = [
            soccer_sport, 
            netball_sport,
            volleyball_sport, 
            darts_sport, 
            table_tennis_males_sport, 
            table_tennis_females_sport, 
            table_tennis_mixed_sport
        ]
        sport_names = [
            'Soccer', 
            'Netball',
            'Volleyball', 
            'Darts', 
            'Table Tennis (Males)', 
            'Table Tennis (Females)', 
            'Table Tennis (Mixed)'
        ]
        
        # Check if all sports exist
        missing_sports = []
        for i, sport in enumerate(specific_sports):
            if not sport:
                missing_sports.append(sport_names[i])
        
        if missing_sports:
            flash(f'Cannot find sports: {", ".join(missing_sports)}. Please make sure these sports exist in the database.', 'danger')
            return redirect(url_for('main.tournament_page'))
        
        # Get start date (tomorrow)
        from datetime import datetime, timedelta
        start_date = datetime.now() + timedelta(days=1)
        
        # Get all teams for these specific sports
        sport_team_ids = []
        for sport in specific_sports:
            if sport:  # Only process if sport exists
                teams = Team.query.filter_by(sport_id=sport.id).all()
                # Remove the restriction for soccer and netball requiring 40+ teams
                sport_team_ids.extend([team.id for team in teams])
        
        # If no teams found for these sports
        if not sport_team_ids:
            flash('No teams found for the specified sports. Please add teams to these sports first.', 'warning')
            return redirect(url_for('main.tournament_page'))
        
        # Get active venues dedicated to these sports only
        sport_ids = [sport.id for sport in specific_sports if sport]
        venues = Venue.query.join(Venue.sports).filter(
            Venue.is_active == True,
            Sport.id.in_(sport_ids)
        ).all()
        venue_ids = [venue.id for venue in venues]
        
        # If no sport-specific venues found, show appropriate message
        if not venue_ids and venues:
            flash(f'No venues found for the specified sports. Tournament cannot be created without dedicated venues.', 'danger')
            return redirect(url_for('main.tournament_page'))
        
        # Use the tournament service to generate separate tournaments for each sport
        from .services.tournament_service import TournamentService
        result = TournamentService.generate_tournaments_for_sports(
            team_ids=sport_team_ids,
            venue_ids=venue_ids,
            start_date=start_date,
            created_by_id=current_user.id
        )
        
        if result['tournaments_created'] > 0:
            flash(f'Successfully created {result["tournaments_created"]} tournaments for soccer, netball, volleyball, darts, and table tennis with {result["total_fixtures"]} matches!', 'success')
        else:
            # Check if it's because tournaments already exist for the selected sports
            existing_tournaments = Tournament.query.filter(
                Tournament.sport_id.in_(sport_ids),
                Tournament.is_finished == False,
                Tournament.is_deleted == False,
                Tournament.status != 'cancelled',
                Tournament.status != 'completed'
            ).all()
            
            if existing_tournaments:
                tournament_info = []
                for tournament in existing_tournaments:
                    tournament_info.append(f"{tournament.name} ({tournament.sport.name})")
                flash(f'Could not create tournaments. Active tournament(s) already exist: {", ".join(tournament_info)}. Please finish or delete them first.', 'warning')
            else:
                flash('No tournaments were created. Make sure you have at least 2 teams for each sport.', 'warning')
                
    except Exception as e:
        flash(f'Error generating tournaments: {str(e)}', 'danger')
    
    return redirect(url_for('main.group_matches'))

@main.route('/test_tournament_details/<int:tournament_id>')
@login_required
def test_tournament_details(tournament_id):
    """View details of a test tournament - main admin only"""
    # Only main admins can view test tournament details
    if not current_user.can_manage_admins():
        flash('You do not have permission to view test tournament details.', 'danger')
        return redirect(url_for('main.index'))
    
    try:
        # Get the tournament
        # Tournament already imported at top
        tournament = Tournament.query.get_or_404(tournament_id)
        
        # Get teams in the tournament
        teams = tournament.teams
        
        # Get matches in the tournament (filtered by tournament_id)
        matches = Match.query.filter_by(tournament_id=tournament_id).all()
        
        # Get standings if this is a group stage tournament, filtered by tournament_id
        standings = {}
        if matches and any(match.stage == 'group' for match in matches):
            # Calculate standings manually, filtered by tournament_id
            from .group_stage_service import GroupStageService
            standings = GroupStageService.get_group_standings(tournament_id)
            
            # Filter standings to only include groups for this tournament
            tournament_standings = {}
            for group_name, group_teams in standings.items():
                # Check if any team in this group belongs to this tournament
                if any(team_data.get('team') and team_data['team'] in teams for team_data in group_teams):
                    tournament_standings[group_name] = group_teams
            
            standings = tournament_standings
        
        return render_template('test/test2.html', 
                             tournament=tournament,
                             teams=teams,
                             matches=matches,
                             standings=standings)
                             
    except Exception as e:
        flash(f'Error loading tournament details: {str(e)}', 'danger')
        return redirect(url_for('main.group_matches'))


@main.route('/simulate_match/<int:match_id>', methods=['POST'])
@login_required
def simulate_match_route(match_id):
    """Simulate a random result for a match with proper redirection - main admin only"""
    # Only main admins can simulate matches
    if not current_user.can_manage_admins():
        flash('You do not have permission to simulate matches.', 'danger')
        return redirect(url_for('main.match_detail', match_id=match_id))
    
    try:
        match = Match.query.get_or_404(match_id)
        
        # Get tournament_id from the match
        tournament_id = match.tournament_id
        
        # Route-level validation per project specification memory
        if match.stage in ['knockout', 'main_bracket']:
            if match.stage == 'knockout':
                progress = GroupStageService.get_tournament_progress(tournament_id)
                if progress.get('tournament_complete'):
                    flash('Tournament is already complete! No matches to simulate.', 'warning')
                    return redirect(url_for('main.knockout_bracket', tournament_id=tournament_id))
            elif match.stage == 'main_bracket':
                from .services.knockout_service import KnockoutService
                all_matches = Match.query.filter_by(stage='main_bracket', tournament_id=tournament_id).all()
                progress = KnockoutService.get_bracket_progress(all_matches)
                if progress.get('tournament_complete'):
                    flash('Tournament is already complete! No matches to simulate.', 'warning')
                    return redirect(url_for('main.knockout_bracket_display', tournament_id=tournament_id))
        
        # Simulate the match - Use proper service based on match type
        if match.stage == 'main_bracket' and match.is_third_place:
            # For third place matches, use KnockoutService to handle bracket progression properly
            from .services.knockout_service import KnockoutService
            match = KnockoutService.simulate_match(match_id)
        else:
            # For other matches, use standard simulation
            match = MatchService.simulate_match_result(match_id)
        
        # Log the match simulation
        from .audit_service import AuditService
        AuditService.log_action(
            action='SIMULATE',
            entity_type='Match',
            entity_id=match_id,
            details={
                'match_id': match.id,
                'home_team_id': match.home_team_id,
                'away_team_id': match.away_team_id,
                'home_team_score': match.home_team_score,
                'away_team_score': match.away_team_score,
                'tournament_id': match.tournament_id,
                'stage': match.stage,
                'group_name': match.group_name,
                'round_number': match.round_number
            }
        )
        
        flash('Random match result has been simulated.', 'success')
    except Exception as e:
        flash('Error simulating match result: ' + str(e), 'danger')
    
    return redirect(url_for('main.match_detail', match_id=match_id))

@main.route('/remove_team_from_standings/<int:team_id>', methods=['POST'])
@login_required
def remove_team_from_standings(team_id):
    """Remove a team from group standings - main admin only"""
    # Only main admins can remove teams from standings
    if not current_user.can_manage_admins():
        flash('You do not have permission to remove teams from standings.', 'danger')
        return redirect(url_for('main.group_matches'))
    
    try:
        team = Team.query.get_or_404(team_id)
        
        # Find which tournament and group this team belongs to
        # Get all matches involving this team to determine the tournament
        matches = Match.query.filter(
            (Match.home_team_id == team_id) | (Match.away_team_id == team_id)
        ).all()
        
        if not matches:
            flash('No matches found for this team.', 'danger')
            return redirect(url_for('main.group_matches'))
        
        # Get the tournament ID from the first match
        tournament_id = matches[0].tournament_id
        
        # Delete all matches involving this team in the tournament
        Match.query.filter(
            (Match.home_team_id == team_id) | (Match.away_team_id == team_id),
            Match.tournament_id == tournament_id
        ).delete()
        
        db.session.commit()
        
        # Log the team removal
        from .audit_service import AuditService
        AuditService.log_action(
            action='REMOVE_TEAM_FROM_STANDINGS',
            entity_type='Team',
            entity_id=int(team_id),
            details={'team_name': team.name, 'tournament_id': tournament_id}
        )
        
        flash(f'Team "{team.name}" removed from standings and all related matches deleted.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error removing team from standings: {str(e)}', 'danger')
    
    return redirect(url_for('main.group_matches'))


@main.route('/add_team_to_standings/<int:tournament_id>/<string:group_name>', methods=['POST'])
@login_required
def add_team_to_standings(tournament_id, group_name):
    """Add a team to group standings - main admin only"""
    # Only main admins can add teams to standings
    if not current_user.can_manage_admins():
        flash('You do not have permission to add teams to standings.', 'danger')
        return redirect(url_for('main.group_matches'))
    
    try:
        # Get the tournament
        tournament = Tournament.query.get_or_404(tournament_id)
        
        # Get current standings for this group to check the limit
        current_standings = GroupStageService.get_group_standings(tournament_id)
        
        # Check if group exists in standings
        if group_name not in current_standings:
            flash(f'Group {group_name} not found in standings.', 'danger')
            return redirect(url_for('main.group_matches'))
        
        # Check if group already has 8 teams (limit)
        if len(current_standings[group_name]) >= 8:
            flash(f'Group {group_name} already has the maximum of 8 teams. Cannot add more teams.', 'danger')
            return redirect(url_for('main.group_matches'))
        
        # Get the team ID from the form
        team_id = request.form.get('team_id')
        if not team_id:
            flash('No team selected.', 'danger')
            return redirect(url_for('main.group_matches'))
        
        team = Team.query.get_or_404(int(team_id))
        
        # Check if team belongs to the same sport as the tournament
        if team.sport_id != tournament.sport_id:
            flash(f'Team "{team.name}" does not belong to the same sport as this tournament.', 'danger')
            return redirect(url_for('main.group_matches'))
        
        # Check if team is already in this tournament
        if team in tournament.teams:
            flash(f'Team "{team.name}" is already part of this tournament.', 'danger')
            return redirect(url_for('main.group_matches'))
        
        # Add team to tournament
        tournament.teams.append(team)
        
        # Add team to the group by creating matches
        # Get all teams currently in this group
        group_teams = [team_data['team'] for team_data in current_standings[group_name]]
        
        # Create matches between the new team and all existing teams in the group
        for existing_team in group_teams:
            # Create home match
            home_match = Match(
                date=datetime.now() + timedelta(days=1),
                location="TBD",
                home_team_id=team.id,
                away_team_id=existing_team.id,
                status='scheduled',
                stage='group',
                group_name=group_name,
                round_number=1,
                tournament_id=tournament_id
            )
            db.session.add(home_match)
            
            # Create away match
            away_match = Match(
                date=datetime.now() + timedelta(days=1),
                location="TBD",
                home_team_id=existing_team.id,
                away_team_id=team.id,
                status='scheduled',
                stage='group',
                group_name=group_name,
                round_number=1,
                tournament_id=tournament_id
            )
            db.session.add(away_match)
        
        db.session.commit()
        
        # Automatically assign sequential match IDs (newest first)
        MatchIdService.assign_sequential_match_ids_newest_first()
        
        # Log the team addition
        from .audit_service import AuditService
        AuditService.log_action(
            action='ADD_TEAM_TO_STANDINGS',
            entity_type='Team',
            entity_id=int(team_id),
            details={'team_name': team.name, 'tournament_id': tournament_id, 'group_name': group_name}
        )
        
        flash(f'Team "{team.name}" added to group {group_name}.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error adding team to standings: {str(e)}', 'danger')
    
    return redirect(url_for('main.group_matches'))


@main.route('/simulate_all_remaining_matches', methods=['POST'])
@login_required
def simulate_all_remaining_matches():
    """Simulate all remaining group stage matches - accessible to all authenticated admins"""
    # All authenticated admins can simulate matches
    try:
        # Get all incomplete group stage matches
        incomplete_matches = Match.query.filter_by(
            stage='group', 
            status='scheduled'
        ).all()
        
        matches_simulated = 0
        for match in incomplete_matches:
            try:
                MatchService.simulate_match_result(match.id)
                matches_simulated += 1
            except Exception as e:
                flash(f'Error simulating match {match.id}: {str(e)}', 'warning')
                continue
        
        # Log the bulk match simulation
        from .audit_service import AuditService
        AuditService.log_action(
            action='SIMULATE_ALL',
            entity_type='Match',
            entity_id=None,
            details={'count': matches_simulated}
        )
        
        flash(f'Successfully simulated {matches_simulated} matches!', 'success')
        
    except Exception as e:
        flash(f'Error simulating matches: {str(e)}', 'danger')
    
    return redirect(url_for('main.group_matches'))

# Add these new routes to your existing routes.py

@main.route('/group_matches')
@login_required
def group_matches():
    """Show group matches organized by tournament and group"""
    try:
        # Use the new tournament service to get matches grouped by tournament
        from .services.tournament_service import TournamentService
        tournaments_data = TournamentService.get_tournaments_with_matches()
        
        # Calculate overall standings and progress for backward compatibility
        # But we'll make sure to namespace them properly
        overall_standings = {}
        overall_progress = {}
        qualified_teams_count = 0
        
        # Check if any tournament has completed group stage
        group_stage_complete = False
        
        # Get standings for each tournament and organize them properly
        tournament_standings = {}
        tournament_progress = {}
        tournament_power_of_2_status = {}  # New: power of 2 status per tournament
        
        for tournament_id, tournament_data in tournaments_data.items():
            # Get standings for this specific tournament
            tournament_standings[tournament_id] = GroupStageService.get_group_standings(tournament_id)
            tournament_progress[tournament_id] = GroupStageService.get_tournament_progress(tournament_id)
            
            # Update overall progress
            overall_progress.update({f"tournament_{tournament_id}_{k}": v for k, v in tournament_progress[tournament_id].items()})
            
            # Check for group stage completion
            if tournament_progress[tournament_id].get('group_stage_complete', False):
                group_stage_complete = True
                
                # Calculate qualified teams for this tournament
                tournament_qualified_count = 0
                for group_standings in tournament_standings[tournament_id].values():
                    tournament_qualified_count += min(2, len(group_standings))
                
                qualified_teams_count += tournament_qualified_count
                
                # Check if this tournament's qualified teams count is power of 2
                from .services.knockout_service import KnockoutService
                tournament_power_of_2_status[tournament_id] = KnockoutService.is_power_of_2(tournament_qualified_count) if tournament_qualified_count > 0 else False
            else:
                tournament_power_of_2_status[tournament_id] = False
        
        # Check if overall qualified teams count is power of 2 (for backward compatibility)
        from .services.knockout_service import KnockoutService
        is_power_of_2_bracket = KnockoutService.is_power_of_2(qualified_teams_count) if qualified_teams_count > 0 else False
        
        # Create a simplified progress object for backward compatibility
        progress = {
            'group_stage_complete': group_stage_complete,
            'group_matches_completed': sum(t.get('completed_group_matches', 0) for t in tournament_progress.values()),
            'total_group_matches': sum(t.get('group_matches', 0) for t in tournament_progress.values()),
            'knockout_matches': sum(t.get('knockout_matches', 0) for t in tournament_progress.values()),
            'knockout_matches_completed': sum(t.get('completed_knockout_matches', 0) for t in tournament_progress.values()),
            'current_knockout_round': 0,
            'champion': None,
            'tournament_started': any(t.get('total_matches', 0) > 0 for t in tournament_progress.values()),
            'tournament_complete': any(t.get('tournament_complete', False) for t in tournament_progress.values())
        }
        
        return render_template('matches/group_matches.html', 
                             tournaments_data=tournaments_data,
                             tournament_standings=tournament_standings,  # Pass standings organized by tournament
                             tournament_progress=tournament_progress,  # Pass progress organized by tournament
                             tournament_power_of_2_status=tournament_power_of_2_status,  # New: power of 2 status per tournament
                             group_matches={},  # Not used anymore, template uses tournaments_data
                             standings={},  # Not used anymore, template uses tournaments_data
                             progress=progress,
                             qualified_teams_count=qualified_teams_count,
                             is_power_of_2_bracket=is_power_of_2_bracket)
    
    except Exception as e:
        flash(f'Error loading group matches: {str(e)}', 'danger')
        # Provide empty data structures to prevent template errors
        return render_template('matches/group_matches.html',
                             tournaments_data={},
                             tournament_standings={},
                             tournament_progress={},
                             tournament_power_of_2_status={},  # New: power of 2 status per tournament
                             group_matches={},
                             standings={},
                             progress={
                                 'group_stage_complete': False,
                                 'group_matches_completed': 0,
                                 'total_group_matches': 0,
                                 'knockout_matches': 0,
                                 'knockout_matches_completed': 0,
                                 'current_knockout_round': 0,
                                 'champion': None,
                                 'tournament_started': False,
                                 'tournament_complete': False
                             },
                             qualified_teams_count=0,
                             is_power_of_2_bracket=False)

@main.route('/standings')
def standings():
    """Show group stage standings"""
    try:
        # Get all tournaments to show standings for each tournament separately
        from .services.tournament_service import TournamentService
        tournaments_data = TournamentService.get_tournaments_with_matches()
        
        # Get standings for each tournament separately
        tournament_standings = {}
        tournament_progress = {}
        
        for tournament_id, tournament_data in tournaments_data.items():
            tournament_standings[tournament_id] = GroupStageService.get_group_standings(tournament_id)
            tournament_progress[tournament_id] = GroupStageService.get_tournament_progress(tournament_id)
        
        return render_template('matches/standings.html', 
                             tournaments_data=tournaments_data,
                             tournament_standings=tournament_standings,
                             tournament_progress=tournament_progress)
    
    except Exception as e:
        flash(f'Error loading standings: {str(e)}', 'danger')
        # Provide empty data structures to prevent template errors
        return render_template('matches/standings.html',
                             standings={},
                             progress={})



@main.route('/update_match_score/<int:match_id>', methods=['POST'])
@login_required
def update_match_score(match_id):
    """Update score for a match - accessible to all authenticated admins"""
    # Check if this is an AJAX request
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.is_json
    
    # All authenticated admins can update match scores
    try:
        home_score = int(request.form.get('home_score', 0)) if not request.is_json else request.json.get('home_score', 0) if request.json else 0
        away_score = int(request.form.get('away_score', 0)) if not request.is_json else request.json.get('away_score', 0) if request.json else 0
        
        # Get the match before updating to capture old scores
        match = Match.query.get_or_404(match_id)
        old_home_score = match.home_score
        old_away_score = match.away_score
        
        # Use proper service based on match stage
        if match.stage in ['knockout', 'main_bracket']:
            # For knockout and main bracket matches, use KnockoutService to handle bracket progression
            from .services.knockout_service import KnockoutService
            match = KnockoutService.update_match_score(match_id, home_score, away_score)
        else:
            # For group stage matches, use GroupStageService
            match = GroupStageService.update_match_score(match_id, home_score, away_score)
        
        # Log the score update
        from .audit_service import AuditService
        AuditService.log_match_score_update(
            match_id=match_id,
            old_home_score=old_home_score,
            old_away_score=old_away_score,
            new_home_score=home_score,
            new_away_score=away_score
        )
        
        if is_ajax:
            # Return JSON response for AJAX requests
            return jsonify({
                'success': True,
                'message': f'Score updated: {match.home_team.name} {home_score}-{away_score} {match.away_team.name}',
                'match_id': match_id,
                'home_score': home_score,
                'away_score': away_score
            })
        else:
            # Return flash message and redirect for regular form submissions
            flash(f'Score updated: {match.home_team.name} {home_score}-{away_score} {match.away_team.name}', 'success')
        
    except ValueError as e:
        if is_ajax:
            return jsonify({
                'success': False,
                'error': str(e)
            }), 400
        else:
            flash(str(e), 'danger')
            # Get match for redirect even if update failed
            match = Match.query.get_or_404(match_id)
    except Exception as e:
        if is_ajax:
            return jsonify({
                'success': False,
                'error': 'Error updating score: ' + str(e)
            }), 500
        else:
            flash('Error updating score: ' + str(e), 'danger')
            # Get match for redirect even if update failed
            match = Match.query.get_or_404(match_id)
    
    # Redirect based on match stage (only for non-AJAX requests)
    if not is_ajax:
        if match.stage in ['knockout', 'main_bracket']:
            # For knockout matches, redirect to knockout bracket
            # For main bracket matches, redirect to bracket display
            if match.stage == 'main_bracket':
                return redirect(url_for('main.knockout_bracket_display', tournament_id=match.tournament_id))
            else:
                return redirect(url_for('main.knockout_bracket', tournament_id=match.tournament_id))
        else:
            # For group stage matches, redirect to group matches
            return redirect(url_for('main.group_matches'))
    else:
        # For AJAX requests, return success
        return jsonify({'success': True})

@main.route('/advance_play_in_to_main_bracket', methods=['POST'])
@login_required
def advance_play_in_to_main_bracket():
    """NEW ROUTE: Advance from play-in phase to main bracket phase - main admin only"""
    # Only main admins can advance play-in winners
    if not current_user.can_manage_admins():
        flash('You do not have permission to advance play-in winners.', 'danger')
        return redirect(url_for('main.knockout_bracket'))
    
    try:
        from .services.knockout_service import KnockoutService
        result = KnockoutService.advance_play_in_winners_to_main_bracket()
        
        flash(
            f'Successfully advanced {result["winners_advanced"]} play-in winners to main bracket! '
            f'{result["main_bracket_matches"]} main bracket matches created for {result["total_teams"]} teams.',
            'success'
        )
        # Try to determine tournament_id for redirect
        any_match = Match.query.first()
        if any_match and any_match.tournament_id:
            return redirect(url_for('main.knockout_bracket_display', tournament_id=any_match.tournament_id))
        else:
            # If we can't determine tournament_id, redirect to index with error
            flash('Could not determine tournament. Please select a tournament to view its bracket.', 'warning')
            return redirect(url_for('main.index'))
        
    except ValueError as e:
        flash(str(e), 'danger')
        # Try to determine tournament_id for redirect
        any_match = Match.query.first()
        if any_match and any_match.tournament_id:
            return redirect(url_for('main.knockout_bracket', tournament_id=any_match.tournament_id))
        else:
            # If we can't determine tournament_id, redirect to index with error
            flash('Could not determine tournament. Please select a tournament to view its bracket.', 'warning')
            return redirect(url_for('main.index'))
    except Exception as e:
        flash(f'Error advancing to main bracket: {str(e)}', 'danger')
        # Try to determine tournament_id for redirect
        any_match = Match.query.first()
        if any_match and any_match.tournament_id:
            return redirect(url_for('main.knockout_bracket', tournament_id=any_match.tournament_id))
        else:
            # If we can't determine tournament_id, redirect to index with error
            flash('Could not determine tournament. Please select a tournament to view its bracket.', 'warning')
            return redirect(url_for('main.index'))

@main.route('/simulate_all_knockout_matches/<int:tournament_id>', methods=['POST'])
@login_required
def simulate_all_knockout_matches(tournament_id):
    """Simulate all remaining knockout matches - main admin only"""
    # Only main admins can simulate all knockout matches
    if not current_user.can_manage_admins():
        return jsonify({
            'success': False,
            'error': 'You do not have permission to simulate matches.'
        }), 403
    
    try:
        # Get all incomplete knockout matches (only stage='knockout', not 'main_bracket')
        incomplete_matches = Match.query.filter_by(
            tournament_id=tournament_id,
            stage='knockout', 
            status='scheduled'
        ).filter(
            Match.home_team_id.isnot(None),
            Match.away_team_id.isnot(None)
        ).order_by(Match.round_number, Match.date).all()
        
        if not incomplete_matches:
            return jsonify({
                'success': False,
                'error': 'No incomplete knockout matches found to simulate.'
            }), 400
        
        matches_simulated = 0
        
        # Simple simulation WITHOUT calling problematic advance methods
        for match in incomplete_matches:
            try:
                # Simulate match using MatchService
                MatchService.simulate_match_result(match.id)
                matches_simulated += 1
            except Exception as e:
                print(f"Error simulating match {match.id}: {e}")
                continue
        
        return jsonify({
            'success': True,
            'matches_simulated': matches_simulated,
            'message': f'Successfully simulated {matches_simulated} knockout matches!'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error simulating knockout matches: {str(e)}'
        }), 500

@main.route('/add_team_to_new_group', methods=['POST'])
@login_required
def add_team_to_new_group_route():
    """Add a team to a new group in a tournament - main admin only"""
    # Only main admins can add teams to new groups
    if not current_user.can_manage_admins():
        flash('You do not have permission to add teams to new groups.', 'danger')
        return redirect(url_for('main.group_matches'))
    
    try:
        # Get form data
        team_id = int(request.form.get('team_id', 0))
        tournament_id = int(request.form.get('tournament_id', 0))
        group_name = request.form.get('group_name', '')
        
        # Use the group stage service to add the team to a new group
        from .group_stage_service import GroupStageService
        result = GroupStageService.add_team_to_new_group(team_id, tournament_id, group_name)
        
        if result['success']:
            flash(result['message'], 'success')
        else:
            flash(result['message'], 'danger')
            
    except Exception as e:
        flash(f'Error adding team to new group: {str(e)}', 'danger')
    
    return redirect(url_for('main.group_matches'))

@main.route('/create_new_group_with_teams', methods=['POST'])
@login_required
def create_new_group_with_teams_route():
    """Create a new group with specified teams in a tournament - main admin only"""
    # Only main admins can create new groups
    if not current_user.can_manage_admins():
        flash('You do not have permission to create new groups.', 'danger')
        return redirect(url_for('main.group_matches'))
    
    try:
        # Get form data
        team_ids = [int(id) for id in request.form.getlist('team_ids')]
        tournament_id = int(request.form.get('tournament_id', 0))
        group_name = request.form.get('group_name', '')
        
        # Use the group stage service to create the new group
        from .group_stage_service import GroupStageService
        result = GroupStageService.create_new_group_with_teams(team_ids, tournament_id, group_name)
        
        if result['success']:
            flash(result['message'], 'success')
        else:
            flash(result['message'], 'danger')
            
    except Exception as e:
        flash(f'Error creating new group: {str(e)}', 'danger')
    
    return redirect(url_for('main.group_matches'))

@main.route('/simulate_all_main_bracket/<int:tournament_id>', methods=['POST'])
@login_required
def simulate_all_main_bracket(tournament_id):
    """Simulate all remaining main bracket matches - main admin only"""
    # Only main admins can simulate all main bracket matches
    if not current_user.can_manage_admins():
        return jsonify({
            'success': False,
            'error': 'You do not have permission to simulate matches.'
        }), 403
    
    try:
        from .services.knockout_service import KnockoutService
        result = KnockoutService.simulate_all_main_bracket_matches()
        
        return jsonify({
            'success': True,
            'matches_simulated': result.get("matches_simulated", 0),
            'tournament_complete': result.get("tournament_complete", False),
            'champion': result.get("champion", {}).get("name", "Unknown") if result.get("champion") else "Unknown",
            'message': f'Successfully simulated {result.get("matches_simulated", 0)} main bracket matches!'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error simulating main bracket matches: {str(e)}'
        }), 500

# In your Flask routes (main.py)
@main.route('/advance_bracket_winners/<int:tournament_id>', methods=['POST'])
def advance_bracket_winners(tournament_id):
    try:
        # Use the proper KnockoutService method for advancing main bracket winners
        from .services.knockout_service import KnockoutService
        KnockoutService.advance_main_bracket_winners(tournament_id)
        
        return jsonify({'success': True, 'message': 'Winners advanced successfully'})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)})

def update_existing_matches(existing_matches, current_round_matches, next_round_num):
    """Update existing next round matches with winners from current round"""
    match_pairs = []
    
    # Pair up matches for the next round
    for i in range(0, len(current_round_matches), 2):
        if i + 1 < len(current_round_matches):
            match_pairs.append((current_round_matches[i], current_round_matches[i + 1]))
    
    # Update existing matches with winners
    for i, (match1, match2) in enumerate(match_pairs):
        if i < len(existing_matches):
            next_match = existing_matches[i]
            
            # Determine winners
            winner1 = match1.home_team if match1.home_score > match1.away_score else match1.away_team
            winner2 = match2.home_team if match2.home_score > match2.away_score else match2.away_team
            
            # Update the next round match
            next_match.home_team = winner1
            next_match.away_team = winner2
            next_match.status = 'scheduled'

def create_next_round_matches(current_round_matches, tournament_id, next_round_num):
    """Create new matches for the next round"""
    match_pairs = []
    
    # Pair up winners for the next round
    for i in range(0, len(current_round_matches), 2):
        if i + 1 < len(current_round_matches):
            match1 = current_round_matches[i]
            match2 = current_round_matches[i + 1]
            
            # Determine winners
            winner1 = match1.home_team if match1.home_score > match1.away_score else match1.away_team
            winner2 = match2.home_team if match2.home_score > match2.away_score else match2.away_team
            
            match_pairs.append((winner1, winner2))
    
    # Create new matches
    for i, (team1, team2) in enumerate(match_pairs):
        next_match = Match(
            tournament_id=tournament_id,
            round_number=next_round_num,
            match_day=f"Round {next_round_num} - Match {i + 1}",
            home_team=team1,
            away_team=team2,
            status='scheduled',
            location='TBD'
        )
        db.session.add(next_match)
    
    # For the final round, also create third place match if needed
    if next_round_num >= 3:  # Assuming semi-finals or later
        create_third_place_match(current_round_matches, tournament_id, next_round_num)

def create_third_place_match(semi_final_matches, tournament_id, final_round_num):
    """Create third place match for semi-final losers"""
    if len(semi_final_matches) >= 2:
        losers = []
        for match in semi_final_matches:
            loser = match.home_team if match.home_score < match.away_score else match.away_team
            losers.append(loser)
        
        if len(losers) == 2:
            third_place_match = Match(
                tournament_id=tournament_id,
                round_number=final_round_num,
                match_day="Third Place Match",
                home_team=losers[0],
                away_team=losers[1],
                status='scheduled',
                location='TBD',
                is_third_place=True
            )
            db.session.add(third_place_match)

            
@main.route('/generate_main_bracket', methods=['POST'])
@login_required
def generate_main_bracket():
    """Transition to main bracket phase after power of 2 is achieved - main admin only"""
    # Only main admins can generate main bracket
    if not current_user.can_manage_admins():
        flash('You do not have permission to generate main bracket.', 'danger')
        return redirect(url_for('main.knockout_bracket'))
    
    try:
        # Get tournament_id from form
        tournament_id = request.form.get('tournament_id', type=int)
        if not tournament_id:
            flash('No tournament specified.', 'danger')
            return redirect(url_for('main.index'))
        
        # Check if any play-in matches exist for this tournament
        play_in_matches = Match.query.filter_by(stage='knockout', round_number=0, tournament_id=tournament_id).all()
        
        if play_in_matches:
            # Check if all play-in matches are completed
            incomplete_play_in = [m for m in play_in_matches if m.status != 'completed']
            if incomplete_play_in:
                flash(f'{len(incomplete_play_in)} play-in matches are still incomplete!', 'warning')
                return redirect(url_for('main.knockout_bracket', tournament_id=tournament_id))
        
        # Check if main bracket already exists for this tournament
        main_bracket_matches = Match.query.filter_by(stage='main_bracket', tournament_id=tournament_id).all()
        if main_bracket_matches:
            flash('Main bracket already exists! Redirecting to bracket display.', 'info')
            return redirect(url_for('main.knockout_bracket_display', tournament_id=tournament_id))
        
        # Get remaining teams and create main bracket for this tournament
        remaining_teams_data = GroupStageService.get_remaining_teams_after_play_in_for_tournament(tournament_id=tournament_id)
        
        # Extract team IDs for main bracket creation
        team_ids = [team_data['team'].id for team_data in remaining_teams_data['remaining_teams']]
        
        # Get sport IDs from the teams to filter venues
        teams = Team.query.filter(Team.id.in_(team_ids)).all()
        sport_ids = list(set(team.sport_id for team in teams))
        
        # Create main bracket using KnockoutService
        from .services.knockout_service import KnockoutService
        from .models import Venue
        
        # Get active venues dedicated to these sports only
        venues = Venue.query.join(Venue.sports).filter(
            Venue.is_active == True,
            Sport.id.in_(sport_ids)
        ).all()
        
        # If no sport-specific venues found, show appropriate message
        if not venues:
            # Get sport names for better error message
            sports = Sport.query.filter(Sport.id.in_(sport_ids)).all()
            sport_names = [sport.name for sport in sports]
            flash(f'No venues found for sports: {", ".join(sport_names)}. Main bracket cannot be created without dedicated venues.', 'danger')
            return redirect(url_for('main.knockout_bracket', tournament_id=tournament_id))
        
        # Always use the tournament-specific function with tournament_id
        result = KnockoutService.create_main_bracket_for_tournament(team_ids, venues=venues, tournament_id=tournament_id)
        
        flash(
            f'Main bracket created! {result["matches_created"]} matches generated for '
            f'{remaining_teams_data["total_remaining"]} teams (Power of 2 bracket).', 
            'success'
        )
        
        # Redirect to knockout_bracket_display with tournament_id
        return redirect(url_for('main.knockout_bracket_display', tournament_id=tournament_id))
        
    except ValueError as e:
        flash(str(e), 'danger')
        # Try to determine tournament_id for redirect
        tournament_id = request.form.get('tournament_id', type=int)
        if tournament_id:
            return redirect(url_for('main.knockout_bracket', tournament_id=tournament_id))
        else:
            # If we can't determine tournament_id, redirect to index with error
            flash('Could not determine tournament. Please select a tournament to view its bracket.', 'warning')
            return redirect(url_for('main.index'))
    except Exception as e:
        flash(f'Error creating main bracket: {str(e)}', 'danger')
        # Try to determine tournament_id for redirect
        tournament_id = request.form.get('tournament_id', type=int)
        if tournament_id:
            return redirect(url_for('main.knockout_bracket', tournament_id=tournament_id))
        else:
            # If we can't determine tournament_id, redirect to index with error
            flash('Could not determine tournament. Please select a tournament to view its bracket.', 'warning')
            return redirect(url_for('main.index'))

@main.route('/generate_complete_knockout', methods=['POST'])
@login_required
def generate_complete_knockout():
    """Generate complete knockout stage including all rounds - main admin only"""
    # Only main admins can generate complete knockout
    if not current_user.can_manage_admins():
        flash('You do not have permission to generate complete knockout stage.', 'danger')
        return redirect(url_for('main.group_matches'))
    
    try:
        if not GroupStageService.is_group_stage_complete():
            flash('Group stage is not complete yet!', 'warning')
            return redirect(url_for('main.group_matches'))
        
        teams_per_group = int(request.form.get('teams_per_group', 2))
        
        # Use the existing method to generate knockout stage
        fixtures_created = GroupStageService.generate_knockout_round(
            teams_per_group=teams_per_group
        )
        
        flash(
            f'Complete knockout stage generated with {fixtures_created} matches! '
            f'Use "Advance Winners" button to progress through rounds.',
            'success'
        )
        return redirect(url_for('main.group_matches'))
        
    except ValueError as e:
        flash(str(e), 'danger')
        return redirect(url_for('main.group_matches'))
    except Exception as e:
        flash(f'Error generating complete knockout stage: {str(e)}', 'danger')
        return redirect(url_for('main.group_matches'))

@main.route('/auto_generate_knockout_for_tournament/<int:tournament_id>', methods=['POST'])
@login_required
def auto_generate_knockout_for_tournament(tournament_id):
    """Automatically generate knockout stage for a specific tournament when group stage is complete - main admin only"""
    # Only main admins can auto-generate knockout
    if not current_user.can_manage_admins():
        flash('You do not have permission to generate knockout stage.', 'danger')
        return redirect(url_for('main.group_matches'))
    
    try:
        # Check if group stage is complete for this tournament
        if not GroupStageService.is_group_stage_complete_for_tournament(tournament_id):
            flash('Group stage is not complete yet for this tournament!', 'warning')
            return redirect(url_for('main.group_matches'))
        
        teams_per_group = int(request.form.get('teams_per_group', 2))
        
        # Get standings for this specific tournament
        standings = GroupStageService.get_group_standings(tournament_id)
        if not standings:
            flash('No group standings available for this tournament', 'danger')
            return redirect(url_for('main.group_matches'))
        
        # Count qualified teams
        qualified_count = 0
        for group_standings in standings.values():
            qualified_count += min(teams_per_group, len(group_standings))
        
        if qualified_count < 2:
            flash(f'Only {qualified_count} teams would qualify. Need at least 2.', 'danger')
            return redirect(url_for('main.group_matches'))
        
        # Check if qualified teams are already a power of 2
        from .services.knockout_service import KnockoutService
        is_power_of_2 = KnockoutService.is_power_of_2(qualified_count)
        
        # Get the tournament to update its status
        from .models import Tournament
        tournament = Tournament.query.get_or_404(tournament_id)
        
        if is_power_of_2:
            # Teams are already power of 2 - create main bracket directly
            result = KnockoutService.create_main_bracket_from_qualified_teams(
                standings, teams_per_group
            )
            
            # Update tournament status
            tournament.status = 'knockout_stage'
            db.session.commit()
            
            flash(
                f'Perfect power of 2! Main bracket created directly with {qualified_count} teams '
                f'({result["matches_created"]} matches generated). No play-in needed!', 
                'success'
            )
            return redirect(url_for('main.knockout_bracket_display', tournament_id=tournament_id))
        else:
            # Teams need play-in round - use existing logic but for specific tournament
            fixtures_created = GroupStageService.generate_knockout_round_for_tournament(
                teams_per_group=teams_per_group,
                tournament_id=tournament_id
            )
            
            # Update tournament status
            tournament.status = 'pre_knockout_stage'
            db.session.commit()
            
            flash(f'Knockout stage generated with {fixtures_created} matches! These matches are labeled as Pre Knockout.', 'success')
            return redirect(url_for('main.knockout_bracket', tournament_id=tournament_id))
            
    except ValueError as e:
        flash(str(e), 'danger')
        return redirect(url_for('main.group_matches'))
    except Exception as e:
        flash(f'Error generating knockout stage: {str(e)}', 'danger')
        return redirect(url_for('main.group_matches'))

@main.route('/clear_group_fixtures', methods=['POST'])
@login_required
def clear_group_fixtures():
    """Clear only group stage fixtures - main admin only"""
    # Only main admins can clear group fixtures
    if not current_user.can_manage_admins():
        flash('You do not have permission to clear group fixtures.', 'danger')
        return redirect(url_for('main.group_matches'))
    
    try:
        result = GroupStageService.clear_tournament_fixtures(
            clear_groups=True, 
            clear_knockout=False
        )
        
        # Log the fixture clear
        from .audit_service import AuditService
        AuditService.log_fixture_clear(
            clear_type='group',
            count=result["group_matches"]
        )
        
        flash(f'Cleared {result["group_matches"]} group stage matches', 'info')
        
    except Exception as e:
        flash(f'Error clearing group fixtures: {str(e)}', 'danger')
    
    return redirect(url_for('main.group_matches'))

@main.route('/clear_knockout_fixtures', methods=['POST'])
@login_required
def clear_knockout_fixtures():
    """Clear only knockout fixtures - main admin only"""
    # Only main admins can clear knockout fixtures
    if not current_user.can_manage_admins():
        flash('You do not have permission to clear knockout fixtures.', 'danger')
        return redirect(url_for('main.matches'))
    
    try:
        result = GroupStageService.clear_tournament_fixtures(
            clear_groups=False, 
            clear_knockout=True
        )
        
        # Log the fixture clear
        from .audit_service import AuditService
        AuditService.log_fixture_clear(
            clear_type='knockout',
            count=result["knockout_matches"]
        )
        
        flash(f'Cleared {result["knockout_matches"]} knockout matches', 'info')
        
    except Exception as e:
        flash(f'Error clearing knockout fixtures: {str(e)}', 'danger')
    
    return redirect(url_for('main.matches'))

@main.route('/clear_all_fixtures', methods=['POST'])
@login_required
def clear_all_fixtures_route():
    """Clear ALL fixtures (both played and scheduled) - main admin only"""
    # Only main admins can clear all fixtures
    if not current_user.can_manage_admins():
        flash('You do not have permission to clear fixtures.', 'danger')
        return redirect(url_for('main.matches'))
    
    try:
        result = GroupStageService.clear_all_fixtures()
        
        # Log the fixture clear
        from .audit_service import AuditService
        AuditService.log_fixture_clear(
            clear_type='all',
            count=result["total_deleted"]
        )
        
        flash(
            f'Successfully cleared ALL fixtures: {result["total_deleted"]} matches deleted '
            f'({result["group_matches"]} group, {result["knockout_matches"]} knockout, '
            f'{result["completed_matches"]} completed, {result["scheduled_matches"]} scheduled)',
            'info'
        )
        
    except Exception as e:
        flash(f'Error clearing all fixtures: {str(e)}', 'danger')
    
    return redirect(url_for('main.matches'))

@main.route('/clear_completed_fixtures', methods=['POST'])
@login_required
def clear_completed_fixtures_route():
    """Clear only completed fixtures, keep scheduled ones - main admin only"""
    # Only main admins can clear completed fixtures
    if not current_user.can_manage_admins():
        flash('You do not have permission to clear fixtures.', 'danger')
        return redirect(url_for('main.matches'))
    
    try:
        result = GroupStageService.clear_completed_fixtures_only()
        
        # Log the fixture clear
        from .audit_service import AuditService
        AuditService.log_fixture_clear(
            clear_type='completed',
            count=result["deleted_count"]
        )
        
        flash(
            f'Successfully cleared {result["deleted_count"]} completed fixtures. '
            f'Scheduled matches are preserved.',
            'info'
        )
        
    except Exception as e:
        flash(f'Error clearing completed fixtures: {str(e)}', 'danger')
    
    return redirect(url_for('main.matches'))


@main.route('/tournament_management')
@login_required
def tournament_management():
    """Tournament management page with cleanup options - main admin only"""
    # Only main admins can access tournament management
    if not current_user.can_manage_admins():
        flash('You do not have permission to access tournament management.', 'danger')
        return redirect(url_for('main.index'))
    
    # Get current tournament stats
    total_matches = Match.query.count()
    group_matches = Match.query.filter_by(stage='group').count()
    knockout_matches = Match.query.filter_by(stage='knockout').count()
    completed_matches = Match.query.filter_by(status='completed').count()
    scheduled_matches = Match.query.filter_by(status='scheduled').count()
    
    # Get existing tournaments
    from .models import Tournament
    tournaments = Tournament.query.all()
    
    # Format the data for the template (same as other routes)
    tournaments_data = []
    for tournament in tournaments:
        teams_count = len(tournament.teams)
        matches_count = len(tournament.matches)
        tournaments_data.append({
            'tournament': tournament,
            'teams_count': teams_count,
            'matches_count': matches_count
        })
    
    stats = {
        'total_matches': total_matches,
        'group_matches': group_matches,
        'knockout_matches': knockout_matches,
        'completed_matches': completed_matches,
        'scheduled_matches': scheduled_matches
    }
    
    return render_template('tournament/tournament_management.html', stats=stats, tournaments=tournaments, tournaments_data=tournaments_data)

@main.route('/matches/<int:match_id>/reschedule', methods=['POST'])
@login_required
def reschedule_match(match_id):
    """Reschedule a match"""
    if not current_user.can_manage_admins():
        flash('You do not have permission to reschedule matches.', 'danger')
        return redirect(url_for('main.index'))
    
    match = Match.query.get_or_404(match_id)
    new_datetime_str = request.form.get('datetime')
    new_location = request.form.get('location')
    new_venue_id = request.form.get('venue_id')
    new_venue = Venue.query.get(new_venue_id) if new_venue_id else None
    
    # Validate datetime
    try:
        new_datetime = datetime.strptime(new_datetime_str, '%Y-%m-%d %H:%M') if new_datetime_str else match.date
    except ValueError:
        return jsonify({'success': False, 'error': 'Invalid date format'}), 400
    
    try:
        # Update match
        match.date = new_datetime
        match.location = new_location
        match.venue_id = new_venue_id if new_venue_id else match.venue_id
        
        db.session.commit()
            
        return jsonify({
            'success': True,
            'message': f'Match rescheduled to {new_datetime.strftime("%Y-%m-%d %H:%M")} at {new_venue.name if new_venue else match.location}'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@main.route('/select_sport/<sport_code>')
@login_required
def select_sport(sport_code):
    """Select a sport for the current session"""
    sport = Sport.query.filter_by(code=sport_code).first()
    if not sport:
        flash('Invalid sport selected.', 'danger')
        return redirect(url_for('main.index'))
    
    session['selected_sport'] = sport_code
    flash(f'Selected {sport.name} for this session.', 'success')
    return redirect(url_for('main.index'))


@main.route('/debug_teams')
def debug_teams():
    """Debug endpoint to check team data"""
    standings = GroupStageService.get_group_standings()
    debug_info = {}
    
    for group_name, teams in standings.items():
        debug_info[group_name] = []
        for team_data in teams:
            team_info = {
                'team_id': team_data['team'].id if team_data['team'] else 'None',
                'team_name': team_data['team'].name if team_data['team'] else 'None',
                'points': team_data['points'],
                'played': team_data['played']
            }
            debug_info[group_name].append(team_info)
    
    return jsonify(debug_info)


@main.route('/debug_standings')
def debug_standings():
    """Debug endpoint to check standings data"""
    standings = GroupStageService.get_group_standings()
    
    debug_info = {
        'standings_type': type(standings).__name__,
        'is_none': standings is None,
        'keys': list(standings.keys()) if standings else [],
        'sample_data': {}
    }
    
    if standings:
        for group_name, teams in list(standings.items())[:2]:  # First 2 groups only
            debug_info['sample_data'][group_name] = []
            for i, team_data in enumerate(teams[:3]):  # First 3 teams only
                team_obj = team_data.get('team') if team_data else None
                debug_info['sample_data'][group_name].append({
                    'index': i,
                    'team': str(team_obj) if team_obj else 'None',
                    'team_id': team_obj.id if team_obj and hasattr(team_obj, 'id') else 'None',
                    'points': team_data.get('points', 0) if team_data else 0
                })
    
    return jsonify(debug_info)

@main.route('/debug_database')
def debug_database():
    """Debug endpoint to check database state"""
    debug_info = {
        'total_teams': Team.query.count(),
        'total_matches': Match.query.count(),
        'group_matches': Match.query.filter_by(stage='group').count(),
        'completed_matches': Match.query.filter_by(status='completed').count(),
        'scheduled_matches': Match.query.filter_by(status='scheduled').count(),
        'knockout_matches': Match.query.filter_by(stage='knockout').count(),
        'sample_matches': [],
        'sample_teams': []
    }
    
    # Get sample matches
    sample_matches = Match.query.limit(5).all()
    for match in sample_matches:
        debug_info['sample_matches'].append({
            'id': match.id,
            'group_name': match.group_name,
            'stage': match.stage,
            'status': match.status,
            'home_team_id': match.home_team_id,
            'away_team_id': match.away_team_id,
            'home_score': match.home_score,
            'away_score': match.away_score
        })
    
    # Get sample teams
    sample_teams = Team.query.limit(5).all()
    for team in sample_teams:
        debug_info['sample_teams'].append({
            'id': team.id,
            'name': team.name
        })
    
    return jsonify(debug_info)

@main.route('/test_standings')
def test_standings():
    """Test the standings function directly"""
    try:
        standings = GroupStageService.get_group_standings()
        
        if standings is None:
            return jsonify({'error': 'Standings returned None'})
        
        return jsonify({
            'success': True,
            'standings_type': type(standings).__name__,
            'num_groups': len(standings),
            'groups': list(standings.keys()),
            'sample_data': {group: [{'team': team_data['team'].name if team_data['team'] else 'None', 
                                   'points': team_data['points']} 
                                  for team_data in teams[:2]]  # First 2 teams per group
                          for group, teams in list(standings.items())[:2]}  # First 2 groups
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'traceback': traceback.format_exc()
        })

# Add to your routes.py

@main.route('/debug_qualified_teams')
def debug_qualified_teams():
    """Debug endpoint to check qualified teams data"""
    try:
        standings = GroupStageService.get_group_standings()
        teams_per_group = 2  # Default value
        
        debug_info = {
            'standings_keys': list(standings.keys()),
            'qualified_teams': [],
            'issues_found': []
        }
        
        # Check each group
        for group_name, group_standings in standings.items():
            debug_info['qualified_teams'].append({
                'group': group_name,
                'total_teams': len(group_standings),
                'teams': []
            })
            
            # Check top teams
            for i in range(min(teams_per_group, len(group_standings))):
                team_data = group_standings[i]
                team_info = {
                    'position': i + 1,
                    'team_data_exists': team_data is not None,
                    'team_object_exists': team_data and 'team' in team_data and team_data['team'] is not None,
                    'team_has_id': team_data and 'team' in team_data and team_data['team'] and hasattr(team_data['team'], 'id'),
                    'team_name': team_data['team'].name if team_data and 'team' in team_data and team_data['team'] else 'None',
                    'team_id': team_data['team'].id if team_data and 'team' in team_data and team_data['team'] and hasattr(team_data['team'], 'id') else 'None'
                }
                
                debug_info['qualified_teams'][-1]['teams'].append(team_info)
                
                # Check for issues
                if not team_info['team_object_exists']:
                    debug_info['issues_found'].append(f"Group {group_name}, position {i+1}: Team object is None")
                elif not team_info['team_has_id']:
                    debug_info['issues_found'].append(f"Group {group_name}, position {i+1}: Team missing ID attribute")
        
        return jsonify(debug_info)
        
    except Exception as e:
        return jsonify({'error': str(e), 'traceback': traceback.format_exc()})

# Replace these routes in your routes.py file:

@main.route('/generate_dynamic_knockout', methods=['POST'])
@login_required
def generate_dynamic_knockout():
    """Generate dynamic knockout stage with play-in integration - main admin only"""
    # Only main admins can generate dynamic knockout
    if not current_user.can_manage_admins():
        flash('You do not have permission to generate dynamic knockout stage.', 'danger')
        return redirect(url_for('main.group_matches'))
    
    try:
        if not GroupStageService.is_group_stage_complete():
            flash('Group stage is not complete yet!', 'warning')
            return redirect(url_for('main.group_matches'))
        
        teams_per_group = int(request.form.get('teams_per_group', 2))
        
        # Use the existing generate_knockout_round method (which only creates play-in)
        result = GroupStageService.generate_knockout_round(
            teams_per_group=teams_per_group
        )
        
        flash(
            f'Play-in knockout stage generated! {result} matches created.',
            'success'
        )
        return redirect(url_for('main.knockout_bracket'))
        
    except ValueError as e:
        flash(str(e), 'danger')
        return redirect(url_for('main.group_matches'))
    except Exception as e:
        flash(f'Error generating dynamic knockout stage: {str(e)}', 'danger')
        return redirect(url_for('main.group_matches'))

@main.route('/advance_knockout_winners_dynamic', methods=['POST'])
@login_required
def advance_knockout_winners_dynamic_route():
    """Advance knockout winners using dynamic system - main admin only"""
    # Only main admins can advance knockout winners dynamically
    if not current_user.can_manage_admins():
        flash('You do not have permission to advance knockout winners.', 'danger')
        return redirect(url_for('main.knockout_bracket'))
    
    try:
        GroupStageService.advance_knockout_winners_dynamic()
        flash('Knockout winners advanced and next rounds created!', 'success')
    except Exception as e:
        flash(f'Error advancing winners: {str(e)}', 'danger')
    
    return redirect(url_for('main.knockout_bracket'))

@main.route('/api/qualified_teams_status')
def api_qualified_teams_status():
    """API endpoint to get current qualified teams status for main bracket"""
    try:
        qualified_data = GroupStageService.get_qualified_teams_for_next_round()
        return jsonify({
            'success': True,
            'bracket_size': qualified_data['bracket_size'],
            'teams_with_byes': len(qualified_data['teams_with_byes']),
            'play_in_winners': len(qualified_data['play_in_winners']),
            'teams_with_byes_list': [{'id': t.id, 'name': t.name} for t in qualified_data['teams_with_byes']],
            'play_in_winners_list': [{'id': t.id, 'name': t.name} for t in qualified_data['play_in_winners']],
            'bracket_ready': len(qualified_data['bracket_teams']) > 0 and len(qualified_data['bracket_teams']) == qualified_data['bracket_size']
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@main.route('/debug_knockout_data/<int:tournament_id>')
def debug_knockout_data(tournament_id):
    """Debug endpoint to check knockout data"""
    try:
        from .services.knockout_service import KnockoutService
        from .models import Tournament, Match
        from sqlalchemy.orm import joinedload
        
        # Get current tournament
        current_tournament = Tournament.query.get(tournament_id)
        if not current_tournament:
            return jsonify({'error': 'Tournament not found'})
        
        # Get main bracket matches
        main_bracket_matches = Match.query.filter_by(stage='main_bracket', tournament_id=tournament_id).options(
            joinedload(Match.home_team),
            joinedload(Match.away_team)
        ).order_by(
            Match.round_number, Match.bracket_position
        ).all()
        
        # If no main_bracket stage matches, check for knockout stage main rounds
        if not main_bracket_matches:
            main_bracket_matches = Match.query.filter(
                Match.stage == 'knockout',
                Match.round_number >= 1,
                Match.tournament_id == tournament_id
            ).options(
                joinedload(Match.home_team),
                joinedload(Match.away_team)
            ).order_by(
                Match.round_number, Match.bracket_position
            ).all()
        
        # Organize matches by round
        rounds = {}
        for match in main_bracket_matches:
            if match.round_number not in rounds:
                rounds[match.round_number] = []
            rounds[match.round_number].append(match)
        
        # Sort rounds
        rounds = dict(sorted(rounds.items()))
        
        # Get progress and champion data
        progress = KnockoutService.get_bracket_progress(main_bracket_matches)
        champion = KnockoutService.get_champion(main_bracket_matches)
        
        # Debug data structure
        debug_data = {
            'tournament': {
                'id': current_tournament.id,
                'name': current_tournament.name,
                'status': current_tournament.status
            },
            'matches_count': len(main_bracket_matches),
            'rounds_count': len(rounds),
            'rounds': list(rounds.keys()),
            'progress': progress,
            'champion': {
                'champion': str(champion.get('champion')) if champion.get('champion') else None,
                'runner_up': str(champion.get('runner_up')) if champion.get('runner_up') else None,
                'third_place': str(champion.get('third_place')) if champion.get('third_place') else None
            }
        }
        
        return jsonify(debug_data)
        
    except Exception as e:
        import traceback
        return jsonify({'error': str(e), 'traceback': traceback.format_exc()})

def serialize_match(match):
    """Helper function to convert a Match object to a JSON-serializable dictionary."""
    if not match:
        return None
    return {
        'id': match.id,
        'home_team': {'id': match.home_team.id, 'name': match.home_team.name} if match.home_team else None,
        'away_team': {'id': match.away_team.id, 'name': match.away_team.name} if match.away_team else None,
        'home_team_id': match.home_team_id,
        'away_team_id': match.away_team_id,
        'home_score': match.home_score,
        'away_score': match.away_score,
        'status': match.status,
        'is_third_place': match.is_third_place,
        'round_number': match.round_number
    }

@main.route('/knockout_bracket_display')
@main.route('/knockout_bracket_display/<int:tournament_id>')
def knockout_bracket_display(tournament_id=None):
    """Display the main bracket with proper team data - each tournament has its own independent bracket"""
    try:
        from .services.knockout_service import KnockoutService
        
        # If no tournament_id provided, try to find the first active tournament
        if not tournament_id:
            from .models import Tournament
            active_tournament = Tournament.query.filter_by(
                is_deleted=False, 
                is_finished=False
            ).first()
            
            if active_tournament:
                tournament_id = active_tournament.id
            else:
                flash('No active tournament found. Please create a tournament first.', 'warning')
                return redirect(url_for('main.tournament_page'))
        
        # Get current tournament
        from .models import Tournament
        current_tournament = Tournament.query.get(tournament_id)
        if not current_tournament:
            flash('Tournament not found.', 'danger')
            return redirect(url_for('main.index'))
        
        print(f"DEBUG: Processing tournament: {current_tournament.id} - {current_tournament.name if current_tournament.name else 'No name'}")
                
        # Get main bracket matches - filtered by tournament
        main_bracket_matches = Match.query.filter_by(stage='main_bracket', tournament_id=tournament_id).options(
            joinedload(Match.home_team),
            joinedload(Match.away_team)
        ).order_by(
            Match.round_number, Match.bracket_position
        ).all()
        
        print(f"DEBUG: Found {len(main_bracket_matches)} main_bracket matches with stage='main_bracket'")
        
        # If no main_bracket stage matches, check for knockout stage main rounds (rounds 1+)
        if not main_bracket_matches:
            main_bracket_matches = Match.query.filter(
                Match.stage == 'knockout',
                Match.round_number >= 1,  # Exclude play-in (round 0)
                Match.tournament_id == tournament_id
            ).options(
                joinedload(Match.home_team),
                joinedload(Match.away_team)
            ).order_by(
                Match.round_number, Match.bracket_position
            ).all()
            
            if main_bracket_matches:
                print(f"DEBUG: Using knockout stage rounds 1+ as main bracket ({len(main_bracket_matches)} matches)")
        
        # Debug each match to find None values
        print(f"DEBUG: === MATCH DEBUGGING ===")
        for i, match in enumerate(main_bracket_matches):
            print(f"Match {i}: ID={match.id}, Stage={match.stage}, Round={match.round_number}")
            print(f"  Home Team: {match.home_team.name if match.home_team else 'None'}")
            print(f"  Away Team: {match.away_team.name if match.away_team else 'None'}")
            print(f"  Home Team Object: {match.home_team}")
            print(f"  Away Team Object: {match.away_team}")
        
        # Organize matches by round with safety checks
        rounds = {}
        for m in main_bracket_matches:
            if m.round_number not in rounds:
                rounds[m.round_number] = []
            rounds[m.round_number].append(serialize_match(m))
        
        # Sort rounds by round number
        rounds = dict(sorted(rounds.items()))
        
        # Get tournament progress with safety
        progress = KnockoutService.get_bracket_progress(main_bracket_matches) if main_bracket_matches else {
            'total_matches': 0,
            'completed_matches': 0,
            'current_round': 0,
            'final_round': 0,
            'tournament_complete': False,
            'can_advance': False
        }
        
        # Get champion with safety
        champion_data = KnockoutService.get_champion(main_bracket_matches) if main_bracket_matches else {
            'champion': None,
            'runner_up': None,
            'third_place': None
        }
        
        # Ensure champion is properly structured
        champion_champion = champion_data.get('champion')
        champion_runner_up = champion_data.get('runner_up')
        champion_third_place = champion_data.get('third_place')
        
        champion = {
            'champion': {'name': champion_champion.name} if champion_champion and hasattr(champion_champion, 'name') else None,
            'runner_up': {'name': champion_runner_up.name} if champion_runner_up and hasattr(champion_runner_up, 'name') else None,
            'third_place': {'name': champion_third_place.name} if champion_third_place and hasattr(champion_third_place, 'name') else None
        }
        
        # Get all tournaments for the dropdown
        all_tournaments = Tournament.query.filter_by(is_deleted=False).all()
        
        # Get group standings with safety
        try:
            group_standings = GroupStageService.get_group_standings(tournament_id)
            # Validate group_standings structure
            if group_standings:
                for group_name, teams in group_standings.items():
                    if teams:
                        for i, team_data in enumerate(teams):
                            if team_data and not hasattr(team_data, 'get'):
                                # Convert to dict if it's not already
                                teams[i] = {'team': team_data, 'points': 0}
        except Exception as e:
            print(f"DEBUG: Error getting group standings: {e}")
            group_standings = {}
        
        print(f"DEBUG: === FINAL DATA CHECK ===")
        print(f"Current Tournament: {current_tournament} (Name: {getattr(current_tournament, 'name', 'No name')})")
        print(f"Matches count: {len(main_bracket_matches)}")
        print(f"Rounds: {list(rounds.keys())}")
        print(f"Progress: {progress}")
        print(f"Champion: {champion}")
        print(f"Group Standings keys: {list(group_standings.keys()) if group_standings else 'None'}")
        
        return render_template('knockout/knockout_bracket_display.html',
                            matches=[serialize_match(m) for m in main_bracket_matches],
                            rounds=rounds,
                            progress=progress,
                            champion=champion,
                            current_tournament=current_tournament,
                            tournament_id=tournament_id,
                            all_tournaments=all_tournaments,
                            group_standings=group_standings)
                         
    except Exception as e:
        print(f"DEBUG: Error in knockout_bracket_display: {str(e)}")
        import traceback
        traceback.print_exc()
        flash(f'Error loading bracket display: {str(e)}', 'danger')
        return redirect(url_for('main.index'))


@main.route('/debug_tournaments')
def debug_tournaments():
    """Debug endpoint to check tournament data"""
    try:
        from .models import Tournament, Match
        import json
        
        result = {
            'tournaments': [],
            'active_tournament': None
        }
        
        # Check all tournaments
        tournaments = Tournament.query.all()
        
        for tournament in tournaments:
            tournament_info = {
                'id': tournament.id,
                'name': tournament.name,
                'sport_id': tournament.sport_id,
                'is_deleted': tournament.is_deleted,
                'is_finished': tournament.is_finished,
                'matches_count': Match.query.filter_by(tournament_id=tournament.id).count(),
                'knockout_matches_count': Match.query.filter(
                    Match.tournament_id == tournament.id,
                    Match.stage.in_(['knockout', 'main_bracket'])
                ).count()
            }
            result['tournaments'].append(tournament_info)
        
        # Check active tournament
        active_tournament = Tournament.query.filter_by(
            is_deleted=False, 
            is_finished=False
        ).first()
        
        if active_tournament:
            result['active_tournament'] = {
                'id': active_tournament.id,
                'name': active_tournament.name
            }
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)})


@main.route('/knockout_bracket/<int:tournament_id>')
@main.route('/knockout_bracket')
def knockout_bracket(tournament_id=None):
    """Display the knockout stage bracket with proper team data and play-in information - each tournament has its own independent bracket"""
    try:
        from .models import Tournament
        
        # Get current tournament if tournament_id provided
        current_tournament = None
        if tournament_id:
            current_tournament = Tournament.query.get(tournament_id)
            if not current_tournament:
                flash('Tournament not found.', 'danger')
                return redirect(url_for('main.index'))
        else:
            # If no tournament_id provided, try to find the first active tournament
            active_tournament = Tournament.query.filter_by(
                is_deleted=False, 
                is_finished=False
            ).first()
            
            if active_tournament:
                current_tournament = active_tournament
                tournament_id = active_tournament.id
            else:
                flash('No active tournament found. Please create a tournament first.', 'warning')
                return redirect(url_for('main.tournament_page'))
        
        # Get all knockout matches, filtered by tournament
        # Include both knockout stage matches (round 0 for play-in, round 1+ for main bracket) 
        # and main_bracket stage matches
        knockout_matches = Match.query.filter(
            Match.tournament_id == tournament_id,
            (Match.stage == 'knockout') | (Match.stage == 'main_bracket')
        ).order_by(
            Match.stage, Match.round_number, Match.date
        ).all()
        
        # Organize matches by round
        rounds = {}
        play_in_matches = []
        
        for match in knockout_matches:
            if match.stage == 'knockout' and match.round_number == 0:  # Play-in round
                play_in_matches.append(match)
            else:
                # For main_bracket or knockout rounds 1+, organize by round
                # Normalize round numbers: knockout stage rounds 1+ should be treated the same as main_bracket rounds
                if match.stage == 'knockout':
                    # For knockout stage matches (round 1+), use the round_number as is
                    round_key = match.round_number
                else:
                    # For main_bracket stage matches, use the round_number as is
                    round_key = match.round_number
                    
                if round_key not in rounds:
                    rounds[round_key] = []
                rounds[round_key].append(match)
        
        # Sort rounds by round number to ensure proper display order
        rounds = dict(sorted(rounds.items()))
        
        # Get tournament progress, filtered by tournament
        progress = GroupStageService.get_tournament_progress(tournament_id)
        champion = GroupStageService.get_tournament_champion()
        
        # Get knockout team status (new progressive elimination data)
        knockout_status = GroupStageService.get_knockout_team_status()
        
        # Get properly qualified teams with real data, using tournament-specific method
        qualified_teams = []
        try:
            qualified_teams_data = GroupStageService.get_properly_qualified_teams_for_tournament(tournament_id=tournament_id)
            qualified_teams = qualified_teams_data
        except:
            qualified_teams = []
        
        # Get play-in round information, using tournament-specific method
        play_in_info = None
        try:
            play_in_info = GroupStageService.get_play_in_round_info_for_tournament(tournament_id=tournament_id)
        except:
            # Fallback to basic calculation
            if qualified_teams:
                N = len(qualified_teams)
                L = 2 ** math.floor(math.log2(N)) if N > 0 else 0
                teams_to_eliminate = N - L
                play_in_games = teams_to_eliminate
                
                play_in_info = {
                    'total_teams': N,
                    'bracket_size': L,
                    'teams_to_eliminate': teams_to_eliminate,
                    'play_in_games': play_in_games,
                    'needs_play_in': teams_to_eliminate > 0,
                    'has_play_in': teams_to_eliminate > 0
                }
            else:
                play_in_info = {
                    'total_teams': 0,
                    'bracket_size': 0,
                    'teams_to_eliminate': 0,
                    'play_in_games': 0,
                    'needs_play_in': False,
                    'has_play_in': False
                }
        
        # Check if main bracket exists
        main_bracket_exists = Match.query.filter_by(
            stage='main_bracket',
            tournament_id=tournament_id
        ).first() is not None
        
        # Check if main bracket is ready to create (all play-in matches completed)
        main_bracket_ready_to_create = False
        if play_in_info and play_in_info['needs_play_in']:
            completed_play_in = len([m for m in play_in_matches if m.status == 'completed'])
            total_play_in = len(play_in_matches)
            if completed_play_in == total_play_in and total_play_in > 0:
                main_bracket_ready_to_create = True
        
        # Get all knockout teams
        all_knockout_teams = []
        if qualified_teams:
            all_knockout_teams = qualified_teams
        
        # Get remaining teams after play-in
        remaining_teams_after_play_in = None
        try:
            remaining_teams_after_play_in = GroupStageService.get_remaining_teams_after_play_in_for_tournament(tournament_id=tournament_id)
        except:
            remaining_teams_after_play_in = None
        
        # Get group standings for this tournament
        group_standings = GroupStageService.get_group_standings(tournament_id)
        
        # Get all tournaments for dropdown
        all_tournaments = Tournament.query.filter_by(is_deleted=False).all()
        
        # Get bracket info
        bracket_info = {
            'total_matches': len(knockout_matches),
            'completed_matches': len([m for m in knockout_matches if m.status == 'completed']),
            'total_teams': len(all_knockout_teams) if all_knockout_teams else 0
        }
        
        # Check if we can advance winners (for admin users)
        can_advance_winners = False
        if current_user.is_authenticated and current_user.can_manage_admins():
            # Check if all play-in matches are completed
            if play_in_matches:
                completed_play_in_matches = [m for m in play_in_matches if m.status == 'completed']
                if len(completed_play_in_matches) == len(play_in_matches) and len(play_in_matches) > 0:
                    can_advance_winners = True
        
        print(f"DEBUG: Rendering knockout_bracket with tournament_id={tournament_id}")
        return render_template('knockout/knockout_bracket.html',
                             rounds=rounds,
                             play_in_matches=play_in_matches,
                             progress=progress,
                             champion=champion,
                             qualified_teams=qualified_teams,
                             play_in_info=play_in_info,
                             knockout_status=knockout_status,
                             can_advance_winners=can_advance_winners,
                             remaining_teams_after_play_in=remaining_teams_after_play_in,
                             main_bracket_exists=main_bracket_exists,
                             main_bracket_ready_to_create=main_bracket_ready_to_create,
                             all_knockout_teams=all_knockout_teams,
                             current_tournament=current_tournament,
                             tournament_id=tournament_id,
                             all_tournaments=all_tournaments,
                             bracket_info=bracket_info,
                             group_standings=group_standings)
                             
    except Exception as e:
        flash(f'Error loading knockout bracket: {str(e)}', 'danger')
        return redirect(url_for('main.index'))



@main.route('/knockout_stage')
@main.route('/knockout_stage/<int:tournament_id>')
def knockout_stage(tournament_id=None):
    """Display the qualified teams for the knockout stage"""
    try:
        from .models import Tournament
        from .group_stage_service import GroupStageService
        
        # If no tournament_id provided, try to find the first active tournament
        if not tournament_id:
            active_tournament = Tournament.query.filter_by(
                is_deleted=False, 
                is_finished=False
            ).first()
            
            if active_tournament:
                tournament_id = active_tournament.id
            else:
                flash('No active tournament found. Please create a tournament first.', 'warning')
                return redirect(url_for('main.tournament_page'))
        
        # Get current tournament
        current_tournament = Tournament.query.get(tournament_id)
        if not current_tournament:
            flash('Tournament not found.', 'danger')
            return redirect(url_for('main.index'))
        
        # Get all tournaments for the dropdown
        all_tournaments = Tournament.query.filter_by(is_deleted=False).all()
        
        # Get group standings for this tournament
        group_standings = GroupStageService.get_group_standings(tournament_id)
        
        return render_template('knockout/knockout_stage.html',
                             current_tournament=current_tournament,
                             tournament_id=tournament_id,
                             all_tournaments=all_tournaments,
                             group_standings=group_standings)
                         
    except Exception as e:
        flash(f'Error loading knockout stage: {str(e)}', 'danger')
        return redirect(url_for('main.index'))


# Add a route to manually advance winners
@main.route('/advance_knockout_winners', methods=['POST'])
@login_required
def advance_knockout_winners_route():
    """Manually advance knockout winners to next round - main admin only"""
    # Only main admins can advance knockout winners
    if not current_user.can_manage_admins():
        flash('You do not have permission to advance knockout winners.', 'danger')
        return redirect(url_for('main.index'))
    
    # Get tournament_id from form or session
    tournament_id = request.form.get('tournament_id', type=int)
    if not tournament_id:
        flash('No tournament specified.', 'danger')
        return redirect(url_for('main.index'))
    
    try:
        GroupStageService.advance_knockout_winners()
        flash('Knockout winners advanced successfully!', 'success')
    except Exception as e:
        flash(f'Error advancing winners: {str(e)}', 'danger')
    
    return redirect(url_for('main.knockout_bracket', tournament_id=tournament_id))

@main.route('/advance_main_bracket_winners', methods=['POST'])
@login_required
def advance_main_bracket_winners():
    """Advance main bracket winners to next round - main admin only"""
    # Only main admins can advance main bracket winners
    if not current_user.can_manage_admins():
        flash('You do not have permission to advance main bracket winners.', 'danger')
        return redirect(url_for('main.index'))
    
    # Get tournament_id from form or session
    tournament_id = request.form.get('tournament_id', type=int)
    if not tournament_id:
        flash('No tournament specified.', 'danger')
        return redirect(url_for('main.index'))
    
    try:
        from .services.knockout_service import KnockoutService
        KnockoutService.advance_main_bracket_winners(tournament_id)
        flash('Main bracket winners advanced successfully!', 'success')
    except Exception as e:
        flash(f'Error advancing winners: {str(e)}', 'danger')
    
    return redirect(url_for('main.knockout_bracket_display', tournament_id=tournament_id))

# VENUE MANAGEMENT ROUTES
@main.route('/venues')
@login_required
def venues():
    """View all venues - main admin only"""
    if not current_user.can_manage_admins():
        flash('You do not have permission to manage venues.', 'danger')
        return redirect(url_for('main.index'))
    
    from .models import Venue, Sport
    # Get venues without eager loading to avoid SQLAlchemy issues
    venues = Venue.query.order_by(Venue.name).all()
    
    # Create venues_ann with venue and sport information for toggle functionality
    venues_ann = []
    for venue in venues:
        sport_names = [sport.name for sport in venue.sports]
        venues_ann.append({
            'venue': venue,
            'sport_names': sport_names,
            'sport_name': ', '.join(sport_names) if sport_names else 'Unknown'
        })
    
    return render_template('venues/venues.html', venues_ann=venues_ann)

@main.route('/create_venue', methods=['GET', 'POST'])
@login_required
def create_venue():
    """Create a new venue - main admin only"""
    if not current_user.can_manage_admins():
        flash('You do not have permission to create venues.', 'danger')
        return redirect(url_for('main.venues'))
    
    from .models import Sport
    sports = Sport.query.order_by(Sport.name).all()
    
    if request.method == 'POST':
        name = request.form.get('name')
        sport_ids = request.form.getlist('sport_ids')  # Get list of selected sport IDs
        location = request.form.get('location')
        capacity = request.form.get('capacity', type=int)
        
        # Basic validation - only require name, at least one sport_id, and location
        if not all([name, location]) or not sport_ids:
            flash('Venue name, at least one sport, and location are required!', 'danger')
            return render_template('venues/create_venue.html', sports=sports)
        
        # Check if venue name already exists
        existing_venue = Venue.query.filter_by(name=name).first()
        if existing_venue:
            flash('A venue with this name already exists!', 'danger')
            return render_template('venues/create_venue.html', sports=sports)
        
        # Check if all selected sports exist
        selected_sports = Sport.query.filter(Sport.id.in_(sport_ids)).all()
        if len(selected_sports) != len(sport_ids):
            flash('Invalid sport selected!', 'danger')
            return render_template('venues/create_venue.html', sports=sports)
        
        # Create venue - only with fields that exist in the model
        venue = Venue(
            name=name,
            location=location,
            capacity=capacity or 0,
            created_by_id=current_user.id
        )
        
        # Add selected sports to venue
        venue.sports = selected_sports
        
        db.session.add(venue)
        db.session.commit()
        
        # Log the venue creation
        from .audit_service import AuditService
        AuditService.log_venue_creation(
            venue_id=venue.id,
            venue_name=venue.name,
            location=venue.location,
            sport_id=selected_sports[0].id if selected_sports else 0  # Log first sport for compatibility
        )
        
        flash('Venue created successfully!', 'success')
        return redirect(url_for('main.venues'))
    
    return render_template('venues/create_venue.html', sports=sports)

@main.route('/edit_venue/<int:venue_id>', methods=['GET', 'POST'])
@login_required
def edit_venue(venue_id):
    """Edit a venue - main admin only"""
    if not current_user.can_manage_admins():
        flash('You do not have permission to edit venues.', 'danger')
        return redirect(url_for('main.venues'))
    
    from .models import Sport
    venue = Venue.query.get_or_404(venue_id)
    sports = Sport.query.order_by(Sport.name).all()
    
    if request.method == 'POST':
        name = request.form.get('name')
        sport_ids = request.form.getlist('sport_ids')  # Get list of selected sport IDs
        location = request.form.get('location')
        capacity = request.form.get('capacity', type=int)
        is_active = request.form.get('is_active') == 'on'
        
        # Basic validation - only require name, at least one sport_id, and location
        if not all([name, location]) or not sport_ids:
            flash('Venue name, at least one sport, and location are required!', 'danger')
            return render_template('venues/edit_venue.html', venue=venue, sports=sports)
        
        # Check if venue name already exists (excluding current venue)
        existing_venue = Venue.query.filter(Venue.name == name, Venue.id != venue_id).first()
        if existing_venue:
            flash('A venue with this name already exists!', 'danger')
            return render_template('venues/edit_venue.html', venue=venue, sports=sports)
        
        # Check if all selected sports exist
        selected_sports = Sport.query.filter(Sport.id.in_(sport_ids)).all()
        if len(selected_sports) != len(sport_ids):
            flash('Invalid sport selected!', 'danger')
            return render_template('venues/edit_venue.html', venue=venue, sports=sports)
        
        # Update venue details
        venue.name = name
        venue.location = location
        venue.capacity = capacity or 0
        venue.is_active = is_active
        
        # Update selected sports for venue
        venue.sports = selected_sports
        
        try:
            db.session.commit()
            
            # Log the venue update
            from .audit_service import AuditService
            AuditService.log_venue_update(
                venue_id=venue.id,
                old_data={
                    'name': venue.name,
                    'sport_id': venue.sports[0].id if venue.sports else None,
                    'location': venue.location,
                    'capacity': venue.capacity,
                    'is_active': venue.is_active
                },
                new_data={
                    'name': name,
                    'sport_id': selected_sports[0].id if selected_sports else 0,
                    'location': location,
                    'capacity': capacity or 0,
                    'is_active': is_active
                }
            )
            
            flash('Venue updated successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating venue: {str(e)}', 'danger')
        
        return redirect(url_for('main.venues'))
    
    return render_template('venues/edit_venue.html', venue=venue, sports=sports)

@main.route('/delete_venue/<int:venue_id>', methods=['POST'])
@login_required
def delete_venue(venue_id):
    """Delete a venue - main admin only"""
    if not current_user.can_manage_admins():
        flash('You do not have permission to delete venues.', 'danger')
        return redirect(url_for('main.venues'))
    
    venue = Venue.query.get_or_404(venue_id)
    
    # Check if venue has matches associated with it
    if venue.matches:
        flash('Cannot delete venue with existing matches. Deactivate it instead.', 'danger')
        return redirect(url_for('main.venues'))
    
    db.session.delete(venue)
    db.session.commit()
    flash('Venue deleted successfully!', 'success')
    return redirect(url_for('main.venues'))

@main.route('/upload_venues_excel')
@login_required
def upload_venues_excel():
    """Upload venues from Excel file - main admin only"""
    # Only main admins can upload venues
    if not current_user.can_manage_admins():
        flash('You do not have permission to upload venues.', 'danger')
        return redirect(url_for('main.index'))
    
    # Get all sports for the form
    sports = Sport.query.order_by(Sport.name.asc()).all()
    return render_template('venues/upload_venues_excel.html', sports=sports)


@main.route('/process_venues_excel', methods=['POST'])
@login_required
def process_venues_excel():
    """Process uploaded Excel file and add venues to database - main admin only"""
    # Only main admins can process venues
    if not current_user.can_manage_admins():
        flash('You do not have permission to process venues.', 'danger')
        return redirect(url_for('main.index'))
    
    try:
        from werkzeug.utils import secure_filename
        import pandas as pd
        import os
        
        # Check if file was uploaded
        if 'excel_file' not in request.files:
            flash('No file selected.', 'danger')
            return redirect(url_for('main.upload_venues_excel'))
        
        file = request.files['excel_file']
        
        if file.filename == '':
            flash('No file selected.', 'danger')
            return redirect(url_for('main.upload_venues_excel'))
        
        if file and file.filename and (file.filename.endswith('.xlsx') or file.filename.endswith('.xls')):
            # Save file temporarily
            filename = secure_filename(file.filename or 'upload.xlsx')
            temp_path = os.path.join('instance', filename)
            file.save(temp_path)
            
            try:
                # Read Excel file
                df = pd.read_excel(temp_path)
                
                # Process venues
                venues_added = 0
                
                # Expected columns: Name, Sport, Location, Capacity
                for index, row in df.iterrows():
                    name = str(row.get('Name', '') or '').strip()
                    sport_codes = str(row.get('Sport', '')) if row.get('Sport') is not None else ''
                    sport_codes = sport_codes.strip()
                    location = str(row.get('Location', '')) if row.get('Location') is not None else ''
                    location = location.strip()
                    capacity = row.get('Capacity', 0)
                    
                    # Validate required fields (only name, sport, and location are required)
                    if not all([name, sport_codes, location]):
                        row_num = "unknown"
                        if index is not None:
                            try:
                                index_str = str(index)
                                if index_str.strip() not in ['', 'nan', 'none']:
                                    row_num = str(int(float(index_str)) + 1)
                            except (ValueError, TypeError):
                                pass
                        flash(f'Missing required fields for venue. Skipping row {row_num}.', 'warning')
                        continue
                    
                    # Split sport codes by comma for multiple sports
                    sport_code_list = [code.strip() for code in sport_codes.split(',') if code.strip()]
                    
                    # Validate sports exist (case-insensitive search)
                    selected_sports = []
                    invalid_sports = []
                    for sport_code in sport_code_list:
                        sport = Sport.query.filter(Sport.code.ilike(sport_code)).first()
                        if sport:
                            selected_sports.append(sport)
                        else:
                            invalid_sports.append(sport_code)
                    
                    if invalid_sports:
                        try:
                            # Convert pandas index to int safely
                            try:
                                index_valid = index is not None and str(index).strip() not in ['', 'nan', 'none']
                            except (ValueError, TypeError):
                                index_valid = False
                            if index_valid:
                                row_num = str(int(str(index)) + 1)
                            else:
                                row_num = "unknown"
                        except (ValueError, TypeError):
                            row_num = "unknown"
                        all_sports = [s.code for s in Sport.query.all()]
                        flash(f'Invalid sport codes "{", ".join(invalid_sports)}" for venue "{name}". Available sports: {", ".join(all_sports)}. Skipping row {row_num}.', 'warning')
                        continue
                    
                    if not selected_sports:
                        try:
                            row_num = str(int(str(index)) + 1)
                        except (ValueError, TypeError):
                            row_num = "unknown"
                        flash(f'No valid sports found for venue "{name}". Skipping row {row_num}.', 'warning')
                        continue
                    
                    # Check if venue name already exists
                    existing_venue = Venue.query.filter_by(name=name).first()
                    if existing_venue:
                        try:
                            row_num = "unknown"
                            try:
                                if index is not None:
                                    index_str = str(index)
                                    if index_str.strip() not in ['', 'nan', 'none']:
                                        row_num = str(int(float(index_str)) + 1)
                            except (ValueError, TypeError):
                                pass
                        except (ValueError, TypeError):
                            row_num = "unknown"
                        flash(f'Venue "{name}" already exists. Skipping row {row_num}.', 'warning')
                        continue
                    
                    # Create the venue
                    venue = Venue(
                        name=name,
                        location=location,
                        capacity=int(capacity) if capacity is not None and str(capacity).strip() != '' and str(capacity).strip().lower() != 'nan' else 0,
                        created_by_id=int(current_user.id)
                    )
                    
                    # Add selected sports to venue
                    venue.sports.extend(selected_sports)
                    
                    db.session.add(venue)
                    db.session.commit()
                    
                    # Log the venue creation
                    try:
                        from .audit_service import AuditService
                        AuditService.log_venue_creation(
                            venue_id=int(venue.id),
                            venue_name=venue.name,
                            location=venue.location,
                            sport_id=selected_sports[0].id if selected_sports else 0  # Log first sport for compatibility
                        )
                    except Exception as audit_error:
                        # Log error but don't stop processing
                        print(f'Error logging venue creation: {str(audit_error)}')
                    
                    venues_added += 1
                    sport_names = ', '.join([sport.name for sport in selected_sports])
                    flash(f'Successfully added venue "{name}" for {sport_names}.', 'success')
                
                flash(f'Successfully added {venues_added} venues.', 'success')
                
            except Exception as e:
                flash(f'Error processing Excel file: {str(e)}', 'danger')
            finally:
                # Clean up temporary file
                try:
                    os.remove(temp_path)
                except:
                    pass
        else:
            flash('Invalid file format. Please upload an Excel file (.xlsx or .xls).', 'danger')
            
    except Exception as e:
        flash(f'Error in process_venues_excel: {str(e)}', 'danger')
    
    return redirect(url_for('main.venues'))

@main.route('/scheduling')
@login_required
def scheduling_page():
    """Scheduling overview page - main admin only"""
    # Only main admins can access scheduling page
    if not current_user.can_manage_admins():
        flash('You do not have permission to access the scheduling page.', 'danger')
        return redirect(url_for('main.index'))
    
    # Get venues and group matches for demonstration
    venues = Venue.query.filter_by(is_active=True).order_by(Venue.name).all()
    group_matches = Match.query.filter_by(stage='group').all()
    
    # Group matches by group
    grouped_matches = SchedulingService.group_matches_by_group(group_matches)
    
    # Calculate group requirements
    group_requirements = {}
    for group_name, matches in grouped_matches.items():
        teams = SchedulingService.get_teams_in_group(matches)
        group_requirements[group_name] = {
            'matches': len(matches),
            'teams': len(teams),
            'teams_list': list(teams)
        }
    
    # Validate scheduling constraints
    validation_results = SchedulingService.validate_scheduling_constraints(group_matches, venues)
    
    # If we have matches and venues, demonstrate scheduling
    scheduling_result = {
        'success': False,
        'message': 'No matches to schedule'
    }
    
    if group_matches and venues:
        # This is just for demonstration - in a real implementation you would 
        # schedule matches based on user input
        try:
            # For demonstration, we'll use a future date
            start_date = datetime.now() + timedelta(days=1)
            
            scheduling_result = SchedulingService.schedule_group_stage_matches(
                group_matches[:3],  # Only schedule first 3 matches for demo
                venues,
                start_date
            )
        except Exception as e:
            scheduling_result = {
                'success': False,
                'message': 'Demo scheduling failed',
                'error': str(e)
            }
    
    return render_template('scheduling/scheduling.html',
                         venues=venues,
                         group_requirements=group_requirements,
                         validation_results=validation_results,
                         scheduling_result=scheduling_result)


@main.route('/api/schedule_group_stage', methods=['POST'])
@login_required
def api_schedule_group_stage():
    """API endpoint to schedule group stage matches - main admin only"""
    # Only main admins can schedule matches
    if not current_user.can_manage_admins():
        return jsonify({'success': False, 'error': 'Permission denied'}), 403
    
    try:
        # Get parameters from request
        data = request.get_json()
        match_ids = data.get('match_ids', [])
        venue_ids = data.get('venue_ids', [])
        start_date_str = data.get('start_date')
        
        # Parse start date
        if start_date_str:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
        else:
            start_date = datetime.now() + + timedelta(days=1)
        
        # Get matches and venues
        matches = Match.query.filter(Match.id.in_(match_ids), Match.stage == 'group').all()
        venues = Venue.query.filter(Venue.id.in_(venue_ids), Venue.is_active == True).all()
        
        if not matches:
            return jsonify({'success': False, 'error': 'No matches found'}), 400
        
        if not venues:
            return jsonify({'success': False, 'error': 'No venues found'}), 400
        
        # Schedule matches using our scheduling service
        result = SchedulingService.schedule_group_stage_matches(matches, venues, start_date)
        return jsonify(result)
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@main.route('/fixtures')
@login_required
def fixtures():
    """Display all fixtures with clash detection and rescheduling options - main admin only"""
    # Only main admins can access fixtures
    if not current_user.can_manage_admins():
        flash('You do not have permission to access fixtures.', 'danger')
        return redirect(url_for('main.index'))
    
    # Get all matches ordered by date (latest at bottom as requested)
    matches = Match.query.order_by(Match.date).all()
    
    return render_template('scheduling/fixtures.html', matches=matches)


@main.route('/api/suggest_reschedule/<int:match_id>', methods=['GET'])
@login_required
def api_suggest_reschedule(match_id):
    """API endpoint to suggest alternative times for a match - main admin only"""
    # Only main admins can get reschedule suggestions
    if not current_user.can_manage_admins():
        return jsonify({'success': False, 'error': 'Permission denied'}), 403
    
    try:
        # Get the match
        match = Match.query.get_or_404(match_id)
        
        # Get sport ID from the match teams
        sport_ids = []
        if match.home_team and match.home_team.sport_id:
            sport_ids.append(match.home_team.sport_id)
        if match.away_team and match.away_team.sport_id:
            sport_ids.append(match.away_team.sport_id)
        
        # Get active venues dedicated to these sports only
        if sport_ids:
            venues = Venue.query.join(Venue.sports).filter(
                Venue.is_active == True,
                Sport.id.in_(sport_ids)
            ).all()
        else:
            # Fallback to all active venues if no sport info available
            venues = Venue.query.filter_by(is_active=True).all()
        
        # Use scheduling service to find available times
        suggestions = []
        
        # For demonstration, suggest times for the next 14 days
        start_date = datetime.now() + timedelta(days=1)
        for i in range(14):
            date = start_date + timedelta(days=i)
            for venue in venues:
                # Skip inactive venues
                if not venue.is_active:
                    continue
                    
                # Get fixed slot times for this venue on this date
                slot_times = SchedulingService.get_fixed_time_slots(venue, date)
                for slot_time in slot_times:
                    # Check if this time slot is available using the scheduling service
                    venue_available = SchedulingService.is_venue_available(venue, slot_time, match_id)
                    home_team_available = SchedulingService.is_team_available(match.home_team_id, slot_time, match_id)
                    away_team_available = SchedulingService.is_team_available(match.away_team_id, slot_time, match_id)
                    
                    if venue_available and home_team_available and away_team_available:
                        suggestions.append({
                            'datetime': slot_time.strftime('%Y-%m-%d %H:%M'),
                            'venue': venue.name,
                            'venue_id': venue.id
                        })
                    
                    # Limit suggestions to prevent overwhelming the user
                    if len(suggestions) >= 20:
                        break
                if len(suggestions) >= 20:
                    break
            if len(suggestions) >= 20:
                break
        
        # If we didn't find enough suggestions, try a broader search
        if len(suggestions) < 5:
            # Try for the next 30 days instead of 14
            for i in range(14, 30):
                date = start_date + timedelta(days=i)
                for venue in venues:
                    # Skip inactive venues
                    if not venue.is_active:
                        continue
                        
                    # Get fixed slot times for this venue on this date
                    slot_times = SchedulingService.get_fixed_time_slots(venue, date)
                    for slot_time in slot_times:
                        # Check if this time slot is available using the scheduling service
                        venue_available = SchedulingService.is_venue_available(venue, slot_time, match_id)
                        home_team_available = SchedulingService.is_team_available(match.home_team_id, slot_time, match_id)
                        away_team_available = SchedulingService.is_team_available(match.away_team_id, slot_time, match_id)
                        
                        if venue_available and home_team_available and away_team_available:
                            suggestions.append({
                                'datetime': slot_time.strftime('%Y-%m-%d %H:%M'),
                                'venue': venue.name,
                                'venue_id': venue.id
                            })
                        
                        # Limit suggestions to prevent overwhelming the user
                        if len(suggestions) >= 20:
                            break
                    if len(suggestions) >= 20:
                        break
                if len(suggestions) >= 20:
                    break
        
        # Sort suggestions by date/time for better user experience
        suggestions.sort(key=lambda x: x['datetime'])
        
        # If still no suggestions, try to provide some alternatives by relaxing constraints
        if len(suggestions) == 0:
            # Try with different venues or times that might require rescheduling other matches
            for i in range(7):
                date = start_date + timedelta(days=i)
                for venue in venues:
                    if not venue.is_active:
                        continue
                        
                    slot_times = SchedulingService.get_fixed_time_slots(venue, date)
                    for slot_time in slot_times:
                        # Check if venue is available (ignore team conflicts for now)
                        venue_available = SchedulingService.is_venue_available(venue, slot_time, match_id)
                        
                        if venue_available:
                            suggestions.append({
                                'datetime': slot_time.strftime('%Y-%m-%d %H:%M'),
                                'venue': venue.name,
                                'venue_id': venue.id,
                                'conflict_warning': 'This time slot may require rescheduling other matches'
                            })
                        
                        if len(suggestions) >= 10:
                            break
                    if len(suggestions) >= 10:
                        break
                if len(suggestions) >= 10:
                    break
            
            # Sort these suggestions as well
            suggestions.sort(key=lambda x: x['datetime'])
        
        return jsonify({
            'success': True,
            'suggestions': suggestions[:20]  # Limit to 20 suggestions
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@main.route('/api/reschedule_match', methods=['POST'])
@login_required
def api_reschedule_match():
    """API endpoint to reschedule a match - main admin only"""
    # Only main admins can reschedule matches
    if not current_user.can_manage_admins():
        return jsonify({'success': False, 'error': 'Permission denied'}), 403
    
    try:
        data = request.get_json()
        match_id = data.get('match_id')
        new_datetime_str = data.get('new_datetime')
        new_venue_id = data.get('new_venue_id')
        
        # Validate input
        if not match_id or not new_datetime_str:
            return jsonify({'success': False, 'error': 'Missing required parameters'}), 400
        
        # Get the match
        match = Match.query.get_or_404(match_id)
        
        # Parse new datetime
        try:
            new_datetime = datetime.strptime(new_datetime_str, '%Y-%m-%d %H:%M')
        except ValueError:
            return jsonify({'success': False, 'error': 'Invalid date format. Use YYYY-MM-DD HH:MM'}), 400
        
        # Get new venue if provided
        new_venue = None
        if new_venue_id:
            new_venue = Venue.query.get(new_venue_id)
            if not new_venue:
                return jsonify({'success': False, 'error': 'Venue not found'}), 404
            
            # Check if venue is active
            if not new_venue.is_active:
                return jsonify({'success': False, 'error': f'Venue {new_venue.name} is not active'}), 400
        
        # Check for conflicts before rescheduling using scheduling service helpers
        if new_venue:
            venue_available = SchedulingService.is_venue_available(new_venue, new_datetime, match_id)
            home_team_available = SchedulingService.is_team_available(match.home_team_id, new_datetime, match_id)
            away_team_available = SchedulingService.is_team_available(match.away_team_id, new_datetime, match_id)
            
            if not venue_available:
                # Find the conflicting match for better error reporting
                conflicting_match = Match.query.filter(
                    Match.venue_id == new_venue.id,
                    Match.date < new_datetime + timedelta(hours=2),
                    Match.date + timedelta(hours=2) > new_datetime
                ).first()
                
                if conflicting_match:
                    conflict_info = f'{conflicting_match.home_team.name} vs {conflicting_match.away_team.name}'
                    return jsonify({'success': False, 'error': f'Venue conflict: {conflict_info} is scheduled at {new_venue.name} at {new_datetime_str}'}), 400
                else:
                    return jsonify({'success': False, 'error': f'Venue conflict: Another match is scheduled at {new_venue.name} at {new_datetime_str}'}), 400
            
            if not (home_team_available and away_team_available):
                conflict_teams = []
                if not home_team_available:
                    conflict_teams.append(match.home_team.name)
                if not away_team_available:
                    conflict_teams.append(match.away_team.name)
                
                # Find the conflicting matches for better error reporting
                conflicting_matches = Match.query.filter(
                    (Match.home_team_id == match.home_team_id) | (Match.away_team_id == match.home_team_id) |
                    (Match.home_team_id == match.away_team_id) | (Match.away_team_id == match.away_team_id),
                    Match.date < new_datetime + timedelta(hours=2),
                    Match.date + timedelta(hours=2) > new_datetime
                ).all()
                
                if conflicting_matches:
                    conflict_info = conflicting_matches[0].home_team.name + ' vs ' + conflicting_matches[0].away_team.name
                    return jsonify({'success': False, 'error': f'Team conflict: {", ".join(conflict_teams)} already playing in {conflict_info} at {new_datetime_str}'}), 400
                else:
                    return jsonify({'success': False, 'error': f'Team conflict: One of the teams is already playing at {new_datetime_str}'}), 400
        
        # Additional validation: Check if new time is in the future
        if new_datetime < datetime.now():
            return jsonify({'success': False, 'error': 'Cannot schedule matches in the past'}), 400
        
        # Update the match
        match.date = new_datetime
        if new_venue:
            match.venue_id = new_venue.id
            match.location = new_venue.name
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Match rescheduled to {new_datetime.strftime("%Y-%m-%d %H:%M")} at {new_venue.name if new_venue else match.location}'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@main.route('/debug_matches/<int:tournament_id>')
def debug_matches(tournament_id):
    matches = Match.query.filter_by(tournament_id=tournament_id).all()
    debug_info = []
    for match in matches:
        debug_info.append({
            'id': match.id,
            'stage': match.stage,
            'round_number': match.round_number,
            'home_team': match.home_team.name if match.home_team else None,
            'away_team': match.away_team.name if match.away_team else None,
            'status': match.status
        })
    return jsonify(debug_info)


# Add this debug route to check team relationships
@main.route('/debug_team_relationships/<int:tournament_id>')
def debug_team_relationships(tournament_id):
    matches = Match.query.filter_by(tournament_id=tournament_id).options(
        joinedload(Match.home_team),
        joinedload(Match.away_team)
    ).all()
    
    debug_info = []
    for match in matches:
        debug_info.append({
            'match_id': match.id,
            'stage': match.stage,
            'round': match.round_number,
            'home_team_id': match.home_team_id,
            'home_team_name': match.home_team.name if match.home_team else 'None/Orphaned',
            'away_team_id': match.away_team_id,
            'away_team_name': match.away_team.name if match.away_team else 'None/Orphaned',
            'status': match.status
        })
    
    return jsonify(debug_info)


@main.route('/download_all_matches')
@login_required
@main_admin_required
def download_all_matches():
    """Download all matches as PDF, sorted from most recent to least recent (newest first)"""
    # Only main admins can download all matches
    if not current_user.can_manage_admins():
        flash('You do not have permission to download all matches.', 'danger')
        return redirect(url_for('main.index'))
    
    try:
        # Get all matches ordered by date descending (most recent first)
        matches = Match.query.order_by(Match.date.desc()).all()
        
        # Create PDF content
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.lib import colors
        from io import BytesIO
        
        styles = getSampleStyleSheet()
        story = []
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1  # Center alignment
        )
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            textColor=colors.darkblue
        )
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            spaceAfter=6
        )
        buf = BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4)
        
        # Title
        story.append(Paragraph("SAIMSA Tournament - All Matches", title_style))
        story.append(Spacer(1, 20))
        
        # Matches section
        story.append(Paragraph("All Matches (Sorted by Date - Most Recent First)", heading_style))
        match_data = [["Match ID", "Date", "Home Team", "Away Team", "Score", "Status", "Stage", "Group", "Round"]]
        for match in matches:
            score = f"{match.home_score}-{match.away_score}" if match.status == 'completed' else "N/A"
            match_data.append([
                str(match.match_id or match.id),
                match.date.strftime('%Y-%m-%d %H:%M') if match.date else 'N/A',
                match.home_team.name if match.home_team else 'TBD',
                match.away_team.name if match.away_team else 'TBD',
                score,
                match.status,
                match.stage,
                match.group_name or '',
                str(match.round_number or '')
            ])
        
        match_table = Table(match_data)
        match_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 0), (-1, -1), 8)
        ]))
        story.append(match_table)
        
        # Build PDF
        doc.build(story)
        buf.seek(0)
        
        # Create response
        from flask import make_response
        response = make_response(buf.getvalue())
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = 'attachment; filename=tournament_data.pdf'
        
        return response
        
    except Exception as e:
        flash(f'Error generating matches download: {str(e)}', 'danger')
        return redirect(url_for('main.index'))

@main.route('/download_matches/<int:tournament_id>')
def download_matches(tournament_id):
    try:
        from reportlab.pdfgen import canvas
        
        tournament = Tournament.query.get_or_404(tournament_id)
        matches = tournament.matches

        output = io.BytesIO()
        pdf = canvas.Canvas(output)

        for match in matches:
            pdf.drawString(100, 750, f'Match ID: {match.id}')
            pdf.drawString(100, 730, f'Player 1: {match.player1.name}')
            pdf.drawString(100, 710, f'Player 2: {match.player2.name}')
            pdf.drawString(100, 690, f'Score: {match.score1}-{match.score2}')
            pdf.drawString(100, 670, f'Date: {match.date}')
            pdf.showPage()

        pdf.save()
        output.seek(0)

        response = make_response(output.getvalue())
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = 'attachment; filename=tournament_data.pdf'
        
        return response
        
    except Exception as e:
        flash(f'Error generating matches download: {str(e)}', 'danger')
        return redirect(url_for('main.tournament_management'))

@main.route('/download_tournament_data/<int:tournament_id>')
@login_required
def download_tournament_data(tournament_id):
    """Download tournament tables and matches as PDF"""
    # All authenticated admins can download tournament data
    # Remove the main admin check to allow all admins to access
    try:
        # Get the tournament
        tournament = Tournament.query.get_or_404(tournament_id)
        
        # Get matches for this tournament ordered by date
        matches = Match.query.filter_by(tournament_id=tournament_id).order_by(Match.date).all()
        
        # Get standings for this tournament
        standings = GroupStageService.get_group_standings(tournament_id)
        
        # Create PDF content
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors
        from io import BytesIO
        
        styles = getSampleStyleSheet()
        story = []
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1  # Center alignment
        )
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            textColor=colors.darkblue
        )
        buf = BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4)
        
        # Title
        story.append(Paragraph(f"SAIMSA Tournament - {tournament.name}", title_style))
        story.append(Paragraph(f"Sport: {tournament.sport.name}", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Tournament Info
        story.append(Paragraph("Tournament Information", heading_style))
        tournament_data = [
            ["Field", "Value"],
            ["Name", tournament.name],
            ["Sport", tournament.sport.name],
            ["Start Date", tournament.start_date.strftime('%Y-%m-%d') if tournament.start_date else 'N/A'],
            ["End Date", tournament.end_date.strftime('%Y-%m-%d') if tournament.end_date else 'N/A'],
            ["Status", tournament.status],
            ["Teams", str(len(tournament.teams))],
            ["Matches", str(len(matches))]
        ]
        
        tournament_table = Table(tournament_data)
        tournament_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 0), (-1, -1), 9)
        ]))
        story.append(tournament_table)
        story.append(Spacer(1, 20))
        
        # Standings section
        if standings:
            story.append(Paragraph("Group Standings", heading_style))
            
            for group_name, group_standings in standings.items():
                story.append(Paragraph(f"Group {group_name}", styles['Heading3']))
                
                standings_data = [["Pos", "Team", "P", "W", "D", "L", "GF", "GA", "GD", "Pts"]]
                for i, team_data in enumerate(group_standings, 1):
                    gd = team_data['goals_for'] - team_data['goals_against']
                    standings_data.append([
                        str(i),
                        team_data['team'].name if team_data['team'] else 'Unknown',
                        str(team_data['played']),
                        str(team_data['won']),
                        str(team_data['drawn']),
                        str(team_data['lost']),
                        str(team_data['goals_for']),
                        str(team_data['goals_against']),
                        str(gd),
                        str(team_data['points'])
                    ])
                
                standings_table = Table(standings_data)
                standings_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.darkgreen),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTSIZE', (0, 0), (-1, -1), 8)
                ]))
                story.append(standings_table)
                story.append(Spacer(1, 15))
        
        # Matches section
        story.append(PageBreak())
        story.append(Paragraph("Tournament Matches", title_style))
        
        if matches:
            match_data = [["Date & Time", "Home Team", "Away Team", "Score", "Status", "Stage", "Group"]]
            for match in matches:
                score = f"{match.home_score}-{match.away_score}" if match.status == 'completed' else "N/A"
                match_data.append([
                    match.date.strftime('%Y-%m-%d %H:%M') if match.date else 'N/A',
                    match.home_team.name if match.home_team else 'TBD',
                    match.away_team.name if match.away_team else 'TBD',
                    score,
                    match.status,
                    match.stage or 'N/A',
                    match.group_name or 'N/A'
                ])
            
            match_table = Table(match_data)
            match_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 0), (-1, -1), 8)
            ]))
            story.append(match_table)
        else:
            story.append(Paragraph("No matches scheduled for this tournament.", styles['Normal']))
        
        # Build PDF
        doc.build(story)
        buf.seek(0)
        
        # Create response
        from flask import make_response
        response = make_response(buf.getvalue())
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename=tournament_{tournament_id}_data.pdf'
        
        return response
        
    except Exception as e:
        flash(f'Error generating tournament data download: {str(e)}', 'danger')
        return redirect(url_for('main.group_matches'))
