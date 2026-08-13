from flask import Flask, jsonify, request, render_template, flash, redirect, session, url_for
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from dotenv import load_dotenv
import os

# Import the database and login manager from extensions.py and the User model from models.py
from extensions import db, login_manager
from models import User

def create_app():

    # Load environment variables from .env file
    load_dotenv()
    
    # Create a Flask application instance
    app = Flask(__name__)
    # Set the secret key for session management
    app.secret_key = os.getenv("SECRET_KEY")

    # Configure the database URI and disable track modifications
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///gekyume.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize the database with the Flask application
    db.init_app(app)
    login_manager.init_app(app)

    # Set the login view for @login_required
    login_manager.login_view = 'login'
    login_manager.login_message = None

    @login_manager.user_loader
    def load_user(user_id):
        # Load the user from the database by ID
        return User.query.get(int(user_id))

    with app.app_context():
        # Create the database tables if they don't exist
        db.create_all()

    @app.route('/')
    @login_required
    def home():
        return render_template("home.html", title="Home")

    @app.route('/login', methods=['GET', 'POST'])
    def login():

        if request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')

            user = User.query.filter_by(username=username).first()

            # Check if the username and password are correct
            if user and user.check_password(password):
                login_user(user)
                return redirect("/")
            else:
                flash('Invalid username or password', 'danger')
                return redirect(url_for('login'))
            

        else:
            return render_template("login.html", title="Login")    
        

    @app.route('/logout')
    @login_required 
    def logout():
        logout_user()
        return redirect(url_for('login'))
        

    return app

if __name__ == '__main__':
        # Create the Flask application instance
        app = create_app()
        # Run the Flask application in debug mode
        app.run(debug=True)
