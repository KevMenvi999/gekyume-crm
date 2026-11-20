# extensions to be used across the application

from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

db = SQLAlchemy()
login_manager = LoginManager()

# AI assistance (Google Gemini): suggested adding CSRF protection for 
# form security and provided the initialization syntax; I integrated it into the extensions module.
csrf = CSRFProtect()