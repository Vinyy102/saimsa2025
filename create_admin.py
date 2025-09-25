import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app, db
from app.models import Admin
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    # Check if admin already exists
    admin = Admin.query.filter_by(username='admin').first()
    if not admin:
        # Create a new admin
        admin = Admin()
        admin.username = 'admin'
        admin.email = 'admin@saimsa.com'
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print('Admin created successfully')
        print(f'Admin ID: {admin.id}')
    else:
        print('Admin already exists')
        print(f'Admin ID: {admin.id}')