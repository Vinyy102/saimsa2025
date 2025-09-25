import sqlite3

conn = sqlite3.connect('instance/saimsa_unified.db')
cursor = conn.cursor()
cursor.execute("SELECT code, name FROM sports WHERE code LIKE '%pool%' OR name LIKE '%Pool%'")
results = cursor.fetchall()
print('Pool-related sports:')
for code, name in results:
    print(f'  - {code}: {name}')
conn.close()