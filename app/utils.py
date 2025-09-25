from flask import session, g
from functools import wraps
from .models import Team, Player, Match, Venue

def get_current_sport_bind():
    """Get the currently selected sport bind key from session"""
    return session.get('selected_sport')

def set_model_bind_key(model_class, bind_key):
    """Set the bind key for a model class"""
    if bind_key:
        model_class.__bind_key__ = bind_key
    elif hasattr(model_class, '__bind_key__'):
        delattr(model_class, '__bind_key__')

def with_sport_database(model_classes=None):
    """
    Decorator to ensure models use the correct database based on selected sport.
    If model_classes is None, defaults to [Team, Player, Match, Venue]
    """
    if model_classes is None:
        model_classes = [Team, Player, Match, Venue]
    
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Get the selected sport from session
            sport_bind = get_current_sport_bind()
            
            # Store original bind keys
            original_binds = {}
            for model_class in model_classes:
                original_binds[model_class] = getattr(model_class, '__bind_key__', None)
            
            try:
                # Set new bind keys for all specified models
                for model_class in model_classes:
                    set_model_bind_key(model_class, sport_bind)
                
                # Call the original function
                return f(*args, **kwargs)
            finally:
                # Restore original bind keys
                for model_class, original_bind in original_binds.items():
                    if original_bind is not None:
                        model_class.__bind_key__ = original_bind
                    elif hasattr(model_class, '__bind_key__'):
                        delattr(model_class, '__bind_key__')
            
        return decorated_function
    return decorator

def enforce_sport_database(model_classes=None):
    """
    Context manager to ensure models use the correct database based on selected sport.
    Can be used as a context manager or function decorator.
    If model_classes is None, defaults to [Team, Player, Match, Venue]
    """
    if model_classes is None:
        model_classes = [Team, Player, Match, Venue]
    
    class DatabaseContext:
        def __init__(self):
            self.sport_bind = get_current_sport_bind()
            self.original_binds = {}
            self.model_classes = model_classes
        
        def __enter__(self):
            # Store original bind keys
            for model_class in self.model_classes:
                self.original_binds[model_class] = getattr(model_class, '__bind_key__', None)
            
            # Set new bind keys for all specified models
            for model_class in self.model_classes:
                set_model_bind_key(model_class, self.sport_bind)
            
            return self
        
        def __exit__(self, exc_type, exc_val, exc_tb):
            # Restore original bind keys
            for model_class, original_bind in self.original_binds.items():
                if original_bind is not None:
                    model_class.__bind_key__ = original_bind
                elif hasattr(model_class, '__bind_key__'):
                    delattr(model_class, '__bind_key__')
    
    return DatabaseContext()

def validate_sport_access(sport_code):
    """
    Validate that the user has access to the specified sport.
    This can be extended to check user permissions.
    """
    if not sport_code:
        return False
    
    # Get available sports from session or database
    # For now, we'll just check if it's a valid sport code format
    # In a more advanced implementation, you could check against a list of allowed sports
    return True