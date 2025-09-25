import psycopg2
from config import Config

try:
    conn = psycopg2.connect(Config.SQLALCHEMY_DATABASE_URI)
    cursor = conn.cursor()
    
    # Check audit_logs table columns
    cursor.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'audit_logs' ORDER BY ordinal_position")
    columns = cursor.fetchall()
    print('Audit_logs table columns:', [col[0] for col in columns])
    
    conn.close()
except Exception as e:
    print('Error:', e)