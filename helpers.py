import string
import random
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

