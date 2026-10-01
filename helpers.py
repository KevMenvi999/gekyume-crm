import string
import random
import humanize
from datetime import datetime, timezone
from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user


# Helper function to generate a random password
def generate_password(length=8):
    # generate a random password using string and random modules
    characters = string.ascii_letters + string.digits
    password = ''.join(random.choices(characters, k=length))
    return password


# Decorator to check if the current user has the 'admin' role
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
def timeago_filter(date):
    # convert an datetime object to a human-readable "time ago" format
    if date is None:
        return ""
    
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    
    # return the humanized time difference
    return humanize.naturaltime(now - date)
