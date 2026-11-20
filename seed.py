# AI assistance (Google Gemini): explained how to structure a Python seed script and 
# use the app context; I wrote the database logic to validate and inject the default admin user.

from app import create_app
from models import User
from extensions import db


# Create the Flask application
app = create_app()

# Seed the database with an admin user
with app.app_context():
    # Check if the user already exists in the database
    existing_user = User.query.filter_by(email='kev@gekyume.com').first()


    if not existing_user:
        # Create a user admin
        admin = User(username='Kevin Villegas', email='kev@gekyume.com', role='admin')
        admin.set_password('test123')

        # save the user to the database
        db.session.add(admin)
        db.session.commit()

        print("Admin user created successfully.")
        print(f"Username: {admin.username}")
        print(f"Email: {admin.email}")
        print("Password: test123")
        print("role: admin")
    else:
        print("Admin user already exists.") 