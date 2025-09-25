import os

class Config:
    APP_NAME = 'SAIMSA 2025'
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
    # PostgreSQL database configuration
    # Format: postgresql://username:password@host:port/database_name
    SQLALCHEMY_DATABASE_URI = 'postgresql://saimsa_user:saimsa_pass@localhost:5432/saimsa_db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False