import psycopg2
from config import Config
from datetime import datetime

try:
    conn = psycopg2.connect(Config.SQLALCHEMY_DATABASE_URI)
    cursor = conn.cursor()
    
    # Test the specific query that was failing
    query = """INSERT INTO audit_logs (timestamp, user_id, action, entity_type, entity_id, details, ip_address) 
               VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING audit_logs.id"""
    
    # Test data similar to the failing query
    test_data = (
        datetime.now(),
        2,
        'DELETE',
        'Team',
        2037,
        '{"team_name": "STEVE TSHWETE LOCAL MUN."}',
        '127.0.0.1'
    )
    
    cursor.execute(query, test_data)
    result = cursor.fetchone()
    conn.rollback()  # Rollback to avoid actually inserting data
    print(f'Successfully executed the failing query, returned id: {result[0] if result else "None"}')
    
    conn.close()
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()