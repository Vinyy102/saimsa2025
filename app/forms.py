from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, SelectMultipleField, widgets, IntegerField, TextAreaField, SelectField, DateTimeField
from wtforms.validators import DataRequired, Email, Length, NumberRange, EqualTo, Regexp
from flask_wtf.file import FileField, FileAllowed
from datetime import datetime

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(message="Please enter your username"),
        Length(min=3, max=20, message="Username must be between 3 and 20 characters"),
        Regexp('^[A-Za-z0-9_]+$', message="Username can only contain letters, numbers, and underscores")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Please enter your password"),
        Length(min=6, message="Password must be at least 6 characters long")
    ])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(message="Please enter a username"), 
        Length(min=4, max=20, message='Username must be between 4 and 20 characters'),
        Regexp('^[A-Za-z0-9_]+$', message="Username can only contain letters, numbers, and underscores")
    ])
    email = StringField('Email', validators=[
        DataRequired(message="Please enter your email"), 
        Email(message="Please enter a valid email address")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Please enter a password"),
        Length(min=6, message='Password must be at least 6 characters long')
    ])
    password2 = PasswordField('Repeat Password', validators=[
        DataRequired(message="Please confirm your password"), 
        EqualTo('password', message='Passwords must match')
    ])
    submit = SubmitField('Register')

class ChangePasswordForm(FlaskForm):
    current_password = PasswordField('Current Password', validators=[DataRequired(message="Please enter your current password")])
    new_password = PasswordField('New Password', validators=[
        DataRequired(message="Please enter a new password"),
        Length(min=6, message='Password must be at least 6 characters long')
    ])
    new_password2 = PasswordField('Repeat New Password', validators=[
        DataRequired(message="Please confirm your new password"), 
        EqualTo('new_password', message='Passwords must match')
    ])
    submit = SubmitField('Change Password')

class CreateAdminForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(message="Please enter a username"), 
        Length(min=4, max=20, message='Username must be between 4 and 20 characters'),
        Regexp('^[A-Za-z0-9_]+$', message="Username can only contain letters, numbers, and underscores")
    ])
    email = StringField('Email', validators=[
        DataRequired(message="Please enter an email"), 
        Email(message="Please enter a valid email address")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Please enter a password"),
        Length(min=6, message='Password must be at least 6 characters long')
    ])
    password2 = PasswordField('Repeat Password', validators=[
        DataRequired(message="Please confirm the password"), 
        EqualTo('password', message='Passwords must match')
    ])
    is_main_admin = BooleanField('Create as Main Admin')
    submit = SubmitField('Create Admin')

class MultiCheckboxField(SelectMultipleField):
    widget = widgets.ListWidget(prefix_label=False)
    option_widget = widgets.CheckboxInput()

class TeamForm(FlaskForm):
    name = StringField('Team Name', validators=[DataRequired(message="Please enter a team name")])
    coach = StringField('Coach Name')
    country = StringField('Country')
    sport = SelectField('Sport / Database', choices=[], validators=[DataRequired(message="Please select a sport")])
    submit = SubmitField('Create Team')

class PlayerForm(FlaskForm):
    name = StringField('Player Name', validators=[DataRequired(message="Please enter a player name")])
    position = SelectField('Position', choices=[
        ('', 'Select Position'),
        ('GS', 'Goal Shooter'),
        ('GA', 'Goal Attack'),
        ('WA', 'Wing Attack'),
        ('C', 'Center'),
        ('WD', 'Wing Defense'),
        ('GD', 'Goal Defense'),
        ('GK', 'Goal Keeper')
    ])
    number = IntegerField('Jersey Number', validators=[NumberRange(min=1, max=99, message="Jersey number must be between 1 and 99")])
    submit = SubmitField('Add Player')

class MatchForm(FlaskForm):
    date = DateTimeField('Match Date', validators=[DataRequired(message="Please enter a match date")], default=datetime.now)
    location = StringField('Location', validators=[DataRequired(message="Please enter a location")])
    home_team_id = SelectField('Home Team', coerce=int, validators=[DataRequired(message="Please select a home team")])
    away_team_id = SelectField('Away Team', coerce=int, validators=[DataRequired(message="Please select an away team")])
    submit = SubmitField('Schedule Match')