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
    existing_user = User.query.filter_by(email='david@gekyume.com').first()


    if not existing_user:
        # Create a user admin
        admin = User(username='David Malan', email='david@gekyume.com', role='admin')
        default_password = 'cs50x2026'  # Set the default password for the admin user   
        admin.set_password('default_password')  # Hash the password before storing it

        # save the user to the database
        db.session.add(admin)
        db.session.commit()

        print("Admin user created successfully.")
        print(f"Username: {admin.username}")
        print(f"Email: {admin.email}")
        print(f"Password: {default_password}")
        print(f"role: {admin.role}")
    else:
        print("Admin user already exists.") 