import secrets
import string
import humanize
from datetime import datetime, timezone
from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user


# Helper function to generate a random password using the secrets module for better security
# AI assistance (GitHub Copilot): suggested replacing 'random' with the 'secrets' module for 
# better security; I implemented the change.
def generate_password(length=8):
    characters = string.ascii_letters + string.digits
    password = ''.join(secrets.choice(characters) for _ in range(length))
    return password


# Decorator to check if the current user has the 'admin' role
# AI assistance (Google Gemini): provided documentation and examples on how to structure a 
# custom decorator in Flask; I wrote the specific logic for the admin role.
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Check if the current user has the 'admin' role
        if current_user.role != 'admin':
            flash('You do not have permission to access this page', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function


# filter to format datetime objects in a human-readable way
# AI assistance (Google Gemini): explained how to create a custom Jinja filter for 
# time formatting; I wrote the logic and integrated it into the app.
def timeago_filter(date):
    # convert an datetime object to a human-readable "time ago" format
    if date is None:
        return ""
    
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    
    # return the humanized time difference
    return humanize.naturaltime(now - date)
