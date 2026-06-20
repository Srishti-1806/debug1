import threading

# Thread-safe storage for current request user
_user = threading.local()

def set_current_user(user):
    """Store the current request user."""
    _user.value = user

def get_current_user():
    """Retrieve the stored current user."""
    return getattr(_user, "value", None)

def clear_current_user():
    """Clear user after request ends."""
    _user.value = None
