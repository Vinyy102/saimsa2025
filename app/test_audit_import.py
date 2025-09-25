#!/usr/bin/env python3
"""
Test script to verify that the AuditLog import error is fixed.
"""

def test_audit_service_import():
    """Test that we can import the AuditService without errors."""
    try:
        # Try to import the AuditService
        from .audit_service import AuditService
        print("✓ Successfully imported AuditService")
        return True
    except ImportError as e:
        print(f"✗ Failed to import AuditService: {e}")
        return False
    except Exception as e:
        print(f"✗ Unexpected error when importing AuditService: {e}")
        return False

def test_audit_log_import():
    """Test that we can import the AuditLog model."""
    try:
        # Try to import the AuditLog model
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        
        # Try direct import
        from ..models import AuditLog
        print("✓ Successfully imported AuditLog model")
        return True
    except ImportError as e:
        print(f"✗ Failed to import AuditLog model: {e}")
        return False
    except Exception as e:
        print(f"✗ Unexpected error when importing AuditLog model: {e}")
        return False

if __name__ == "__main__":
    print("Testing AuditLog import fix...")
    print("=" * 40)
    
    # Test imports
    audit_service_success = test_audit_service_import()
    audit_log_success = test_audit_log_import()
    
    print("\n" + "=" * 40)
    if audit_service_success and audit_log_success:
        print("✓ All tests passed! The import error should be fixed.")
    else:
        print("✗ Some tests failed. The import error may still exist.")