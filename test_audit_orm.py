from app import create_app
from app.models import AuditLog

app = create_app()

with app.app_context():
    try:
        # Test creating an audit log entry using ORM
        audit_log = AuditLog(
            user_id=2,
            action='DELETE',
            entity_type='Team',
            entity_id=2037,
            details='{"team_name": "STEVE TSHWETE LOCAL MUN."}',
            ip_address='127.0.0.1'
        )
        
        from app import db
        db.session.add(audit_log)
        db.session.commit()
        
        print(f'Successfully created audit log entry with id: {audit_log.id}')
        
        # Clean up - delete the test entry
        db.session.delete(audit_log)
        db.session.commit()
        
    except Exception as e:
        print(f'Error: {e}')
        import traceback
        traceback.print_exc()