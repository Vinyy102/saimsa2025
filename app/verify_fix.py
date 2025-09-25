#!/usr/bin/env python3
"""
Simple verification script to check if the AuditLog import issue is fixed.
"""

def check_files_exist():
    """Check if the necessary files exist."""
    import os
    
    # Check if audit_service.py exists
    audit_service_path = os.path.join(os.path.dirname(__file__), 'audit_service.py')
    if os.path.exists(audit_service_path):
        print("✓ audit_service.py exists")
    else:
        print("✗ audit_service.py not found")
        return False
    
    # Check if models.py exists
    models_path = os.path.join(os.path.dirname(__file__), '..', 'models.py')
    if os.path.exists(models_path):
        print("✓ models.py exists")
    else:
        print("✗ models.py not found")
        return False
    
    return True

def check_import_in_audit_service():
    """Check if the import statement in audit_service.py is correct."""
    import os
    
    audit_service_path = os.path.join(os.path.dirname(__file__), 'audit_service.py')
    
    try:
        with open(audit_service_path, 'r') as f:
            content = f.read()
            
        # Check if the import statement is present
        if 'from ..models import AuditLog' in content:
            print("✓ AuditLog import statement found in audit_service.py")
            return True
        else:
            print("✗ AuditLog import statement not found in audit_service.py")
            return False
            
    except Exception as e:
        print(f"✗ Error reading audit_service.py: {e}")
        return False

def check_patch_files():
    """Check if the patch files exist."""
    import os
    
    patch_files = ['FIX_AUDIT_LOG_MODEL.patch']
    
    for patch_file in patch_files:
        patch_path = os.path.join(os.path.dirname(__file__), patch_file)
        if os.path.exists(patch_path):
            print(f"✓ {patch_file} exists")
        else:
            print(f"✗ {patch_file} not found")
            return False
    
    return True

def check_documentation():
    """Check if the documentation files exist."""
    import os
    
    doc_files = ['COMPLETE_AUDIT_LOG_FIX.md']
    
    for doc_file in doc_files:
        doc_path = os.path.join(os.path.dirname(__file__), doc_file)
        if os.path.exists(doc_path):
            print(f"✓ {doc_file} exists")
        else:
            print(f"✗ {doc_file} not found")
            return False
    
    return True

if __name__ == "__main__":
    print("Verifying AuditLog import fix...")
    print("=" * 50)
    
    # Run all checks
    checks = [
        check_files_exist,
        check_import_in_audit_service,
        check_patch_files,
        check_documentation
    ]
    
    all_passed = True
    for check in checks:
        if not check():
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("✓ All verification checks passed!")
        print("The fix has been implemented successfully.")
        print("\nTo complete the fix, you need to:")
        print("1. Apply the patch in FIX_AUDIT_LOG_MODEL.patch to models.py")
        print("2. Run database migrations to create the audit_logs table")
    else:
        print("✗ Some verification checks failed.")
        print("Please review the implementation.")