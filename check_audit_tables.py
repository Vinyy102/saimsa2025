import psycopg2
from config import Config

try:
    conn = psycopg2.connect(Config.SQLALCHEMY_DATABASE_URI)
    cursor = conn.cursor()
    
    # Check for tables with 'audit' in the name
    cursor.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND tablename LIKE '%audit%'")
    tables = cursor.fetchall()
    print('Audit tables:', [table[0] for table in tables])
    
    conn.close()
except Exception as e:
    print('Error:', e)