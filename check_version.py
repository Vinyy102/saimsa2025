import psycopg2
from config import Config

try:
    conn = psycopg2.connect(Config.SQLALCHEMY_DATABASE_URI)
    cursor = conn.cursor()
    
    # Check current alembic version
    cursor.execute("SELECT * FROM alembic_version")
    versions = cursor.fetchall()
    print('Current alembic versions:', versions)
    
    conn.close()
except Exception as e:
    print('Error:', e)