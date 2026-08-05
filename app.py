from flask import Flask, app, jsonify, request, render_template, flash, redirect, session, url_for
from flask_session import Session
from cachelib.file import FileSystemCache
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from dotenv import load_dotenv
import os

def create_app():

    # Load environment variables from .env file
    load_dotenv()
    
    # Create a Flask application instance
    app = Flask(__name__)
    # Set the secret key for session management
    app.secret_key = os.getenv("SECRET_KEY")

    # Configure session to use cachelib with FileSystemCache
    app.config["SESSION_TYPE"] = "cachelib" 
    app.config["SESSION_CACHE_DIR"] = FileSystemCache(threshold=500, cache_dir="./flask_session")
    app.config["SESSION_SERIALIZATION_FORMAT"] = "json"

    # Initialize the session extension
    Session(app)


    # Initialize Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)

    # Set the login view for @login_required
    login_manager.login_view = 'login'
    login_manager.login_message = None

    # Define a user class for Flask-Login
    class User(UserMixin):
        def __init__(self, id, username):
            self.id = id
            self.username = username

    # User loader callback for Flask-Login
    @login_manager.user_loader
    def load_user(user_id):
        if user_id == "100":
            return User("100", "Kev")
        return None

    @app.route('/')
    @login_required
    def home():
        return render_template("home.html", title="Home")

    @app.route('/login', methods=['GET', 'POST'])
    def login():

        if request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')

            # Check if the username and password are correct
            if username == 'Kev' and password == 'password':
                dummy_user = User("100", "username")
                login_user(dummy_user)
            else:
                flash('Invalid username or password', 'danger')

            return redirect("/")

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
        APP = create_app()
        # Run the Flask application in debug mode
        app.run(debug=True)
