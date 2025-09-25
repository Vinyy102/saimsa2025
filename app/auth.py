from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from . import db
from .models import Admin, Sport
from .forms import LoginForm, RegistrationForm, ChangePasswordForm, CreateAdminForm
from .utils import validate_sport_access
import logging
from datetime import datetime, timedelta

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Utility: get current sport bind from session
def get_current_sport_bind():
    return session.get('selected_sport')

# Decorators for role-based access
def main_admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not getattr(current_user, 'is_main_admin', False):
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


def management_admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            abort(403)
        sport_code = get_current_sport_bind()
        if not current_user.can_manage_sport(sport_code):
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


def sports_admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            abort(403)
        sport_code = get_current_sport_bind()
        if not current_user.can_update_scores(sport_code):
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

auth = Blueprint('auth', __name__)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    # Redirect if already authenticated
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = LoginForm()
    
    if form.validate_on_submit():
        # Enhanced security logging
        logger.info(f"Login attempt for username: {form.username.data}")
        
        # Rate limiting check (simple implementation)
        login_attempts = session.get('login_attempts', 0)
        last_attempt = session.get('last_attempt', None)
        
        if login_attempts >= 5:
            if last_attempt:
                # Check if 15 minutes have passed
                time_diff = datetime.now() - datetime.fromisoformat(last_attempt)
                if time_diff < timedelta(minutes=15):
                    flash('Too many failed login attempts. Please try again in 15 minutes.', 'danger')
                    logger.warning(f"Account lockout for user: {form.username.data}")
                    return render_template('auth/login.html', title='Sign In', form=form)
        
        admin = Admin.query.filter_by(username=form.username.data).first()
        
        # Enhanced security: Check both username and password
        if admin and admin.check_password(form.password.data):
            # Reset login attempts on successful login
            session.pop('login_attempts', None)
            session.pop('last_attempt', None)
            
            login_user(admin, remember=form.remember_me.data, duration=timedelta(days=7) if form.remember_me.data else None)
            flash('🎉 Login successful! Welcome back.', 'success')
            
            # Set a default sport in session (first available sport)
            sport = Sport.query.first()
            if sport:
                session['selected_sport'] = sport.code
                logger.info(f"User {admin.username} logged in with default sport: {sport.name}")
            
            # Log the successful login
            logger.info(f"Successful login for user: {admin.username}")
            
            # Redirect to next page if specified, otherwise to index
            next_page = request.args.get('next')
            if next_page:
                # Security: Ensure the next parameter is relative
                if next_page.startswith('/') or next_page.startswith(url_for('main.index')[:4]):
                    return redirect(next_page)
            
            return redirect(url_for('main.index'))
        else:
            # Increment login attempts
            session['login_attempts'] = login_attempts + 1
            session['last_attempt'] = datetime.now().isoformat()
            
            flash('❌ Invalid username or password. Please try again.', 'danger')
            logger.warning(f"Failed login attempt for username: {form.username.data}")
    
    return render_template('auth/login.html', title='Sign In', form=form)

@auth.route('/logout')
@login_required
def logout():
    # Clear selected bind and logout
    session.pop('selected_sport', None)
    # Clear login attempts
    session.pop('login_attempts', None)
    session.pop('last_attempt', None)
    
    logout_user()
    flash('👋 You have been logged out successfully.', 'info')
    return redirect(url_for('main.index'))

@auth.route('/register', methods=['GET', 'POST'])
@login_required
def register():
    # Only main admin can register new admins
    if not current_user.can_manage_admins():
        flash('You do not have permission to register new admins.', 'danger')
        return redirect(url_for('auth.user_management'))
    
    form = CreateAdminForm()
    if form.validate_on_submit():
        # Check if username already exists
        existing_admin = Admin.query.filter_by(username=form.username.data).first()
        if existing_admin:
            flash('Username already exists. Please choose a different one.', 'danger')
            return render_template('auth/create_admin.html', title='Create Admin', form=form)
        
        # Check if email already exists
        existing_email = Admin.query.filter_by(email=form.email.data).first()
        if existing_email:
            flash('Email already registered. Please use a different email.', 'danger')
            return render_template('auth/create_admin.html', title='Create Admin', form=form)
        
        # Create new admin - allow main admin to create other main admins
        admin = Admin()
        admin.username = form.username.data
        admin.email = form.email.data
        admin.is_main_admin = form.is_main_admin.data if hasattr(form, 'is_main_admin') else False
        admin.created_by_id = current_user.id
        admin.set_password(form.password.data)
        
        db.session.add(admin)
        db.session.commit()
        
        role_name = 'Main Admin' if admin.is_main_admin else 'Admin'
        flash(f'✅ {role_name} {admin.username} created successfully!', 'success')
        logger.info(f"New admin created: {admin.username} by {current_user.username}")
        return redirect(url_for('auth.user_management'))
    
    return render_template('auth/create_admin.html', title='Create Admin', form=form)

@auth.route('/user_management')
@login_required
def user_management():
    """User management page - view all admins"""
    admins = Admin.query.order_by(Admin.created_at.desc()).all()
    return render_template('auth/user_management.html', title='User Management', admins=admins)

@auth.route('/delete_user/<int:user_id>', methods=['POST'])
@login_required
def delete_user(user_id):
    """Delete a user (main admin can delete all admins, including other main admins)"""
    if not current_user.can_manage_admins():
        flash('You do not have permission to delete users.', 'danger')
        return redirect(url_for('auth.user_management'))
    
    if user_id == current_user.id:
        flash('You cannot delete your own account.', 'danger')
        return redirect(url_for('auth.user_management'))
    
    admin = Admin.query.get_or_404(user_id)
    
    # Allow main admin to delete other main admins
    # (but still prevent deleting self)
    
    try:
        db.session.delete(admin)
        db.session.commit()
        flash(f'🗑️ Admin {admin.username} has been deleted.', 'success')
        logger.info(f"Admin deleted: {admin.username} by {current_user.username}")
    except Exception as e:
        db.session.rollback()
        flash('❌ Error deleting user. Please try again.', 'danger')
        logger.error(f"Error deleting admin {admin.username}: {str(e)}")
    
    return redirect(url_for('auth.user_management'))

@auth.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Change current user's password"""
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            flash('❌ Current password is incorrect.', 'danger')
            return render_template('auth/change_password.html', title='Change Password', form=form)
        
        current_user.set_password(form.new_password.data)
        db.session.commit()
        flash('✅ Your password has been changed successfully.', 'success')
        logger.info(f"Password changed for user: {current_user.username}")
        return redirect(url_for('auth.user_management'))
    
    return render_template('auth/change_password.html', title='Change Password', form=form)

@auth.route('/profile')
@login_required
def profile():
    """View current user profile"""
    return render_template('auth/profile.html', title='Profile')