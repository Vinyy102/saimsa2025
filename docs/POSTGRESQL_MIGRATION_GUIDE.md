# PostgreSQL Migration Guide for SAIMSA 2025

This document provides step-by-step instructions for migrating your SAIMSA 2025 application from SQLite to PostgreSQL.

## Prerequisites

1. PostgreSQL installed and running on your system
2. DBeaver or another PostgreSQL client installed
3. Python packages updated (psycopg2-binary added)

## Migration Steps

### 1. Create PostgreSQL Database and User

Using DBeaver or psql, execute the following SQL commands:

```sql
-- Create the database user
CREATE USER saimsa_user WITH PASSWORD 'saimsa_pass';

-- Create the database
CREATE DATABASE saimsa_db WITH OWNER saimsa_user;

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE saimsa_db TO saimsa_user;
```

### 2. Update Environment Configuration

The application is already configured to use PostgreSQL with the following connection string:
```
postgresql://saimsa_user:saimsa_pass@localhost:5432/saimsa_db
```

### 3. Initialize Database Tables

With the new PostgreSQL configuration, initialize the database tables:

```bash
cd c:\Users\Rafumane Masehle\OneDrive\Desktop\netball
python -m flask db upgrade
```

### 4. Migrate Existing Data (Optional)

If you have existing data in SQLite that you want to migrate to PostgreSQL:

1. Export data from SQLite using a tool like DB Browser for SQLite
2. Import the data into PostgreSQL using DBeaver

Alternatively, you can recreate the data by:
1. Running the application to create the initial admin user
2. Recreating any test data you need

### 5. Test the Migration

1. Start the application:
   ```bash
   python run.py
   ```

2. Access the application in your browser at http://localhost:5000

3. Verify that you can log in with the default admin account:
   - Username: admin
   - Password: admin123

## PostgreSQL-Specific Considerations

### Data Types

The application has been designed to work with both SQLite and PostgreSQL. All data types used are compatible with both databases.

### Auto-increment Fields

PostgreSQL handles auto-increment fields differently than SQLite. The SQLAlchemy ORM abstracts these differences, so no code changes are required.

### String Length Limitations

PostgreSQL has different default string length limitations than SQLite. The application uses explicit length specifications for all string fields, ensuring compatibility.

## Troubleshooting

### Common Issues

1. **Connection Refused**: Ensure PostgreSQL is running and accepting connections on localhost:5432

2. **Authentication Failed**: Verify the username and password in the connection string

3. **Database Does Not Exist**: Make sure you've created the database and user as described above

4. **Permission Denied**: Ensure the user has the necessary privileges on the database

### Checking PostgreSQL Status

On Windows, you can check if PostgreSQL is running by:
1. Opening Services (services.msc)
2. Looking for PostgreSQL service
3. Ensuring it's in the "Running" state

### Verifying Connection

You can test the connection using psql:
```bash
psql -h localhost -p 5432 -U saimsa_user -d saimsa_db
```

## Rollback Plan

If you need to revert to SQLite:

1. Update config.py to use SQLite:
   ```python
   SQLALCHEMY_DATABASE_URI = 'sqlite:///saimsa_unified.db'
   ```

2. Run the migrations to ensure the schema is correct:
   ```bash
   python -m flask db upgrade
   ```

## Benefits of PostgreSQL

1. **Better Performance**: PostgreSQL typically offers better performance for complex queries
2. **Advanced Features**: Supports advanced features like JSON fields, full-text search, and more
3. **Scalability**: Better suited for larger datasets and higher concurrency
4. **Data Integrity**: Stronger data integrity constraints and ACID compliance
5. **Production Ready**: More suitable for production deployments

## Migration Status

✅ **Migration Complete**: The application is now successfully running on PostgreSQL with all tables properly created and migrations applied.

## Next Steps

After successfully migrating to PostgreSQL, consider:

1. Setting up proper database backups
2. Configuring connection pooling for better performance
3. Setting up monitoring and logging for the database
4. Implementing proper user management for database access