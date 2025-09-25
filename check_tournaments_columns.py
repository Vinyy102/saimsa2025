import psycopg2
from config import Config

try:
    conn = psycopg2.connect(Config.SQLALCHEMY_DATABASE_URI)
    cursor = conn.cursor()
    
    # Check tournaments table columns
    cursor.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'tournaments' ORDER BY ordinal_position")
    columns = cursor.fetchall()
    print('Tournaments table columns:', [col[0] for col in columns])
    
    conn.close()
except Exception as e:
    print('Error:', e)