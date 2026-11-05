from flask import Flask, app, jsonify, request, render_template, flash, redirect, session, url_for
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from dotenv import load_dotenv
import os, string, random
# Import the database and login manager from extensions.py and the User model from models.py
from extensions import db, login_manager, csrf
from models import User, Client, Product, Order, OrderItem, MovementStock, Lead
# Import the wraps function from functools for creating decorators
from functools import wraps
# Import the datetime module for handling date and time
from datetime import datetime, timezone, timedelta
# import the helper functions from helpers.py
from helpers import generate_password, admin_required, timeago_filter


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
    
    # config 30 days of session lifetime
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)
    
    
    # give to jinja the timeago_filter to use it in the templates
    app.jinja_env.filters['timeago'] = timeago_filter    
    
    # Initialize the database with the Flask application
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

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
    def home():
        # If the user is already authenticated, redirect them to the dashboard
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))   
        return render_template("home.html", title="Home")
    
    
    @app.route('/submit_lead', methods=['POST'])
    def submit_lead():
        # Capture the lead information from the form submission
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')

        # Validate that both name and email are provided, if not, flash an error message and redirect to the home page
        if not name or not email:
            flash('Please provide both name and email', 'danger')
            return redirect(url_for('home'))
        # such as saving it to a database or sending an email notification.
        try: 
            lead = Lead(name=name, email=email, message=message)
            db.session.add(lead)
            db.session.commit()
            # For now, we'll just flash a success message and redirect to the home page.
            if current_user.is_authenticated and current_user.role == 'admin':
                flash('Lead submitted successfully.', 'success')
                return redirect(url_for('leads'))
            else:
                flash('Thank you for your interest! We will get back to you soon.', 'success')
                return redirect(url_for('home'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while submitting your lead. Please try again.', 'danger')
            
        return redirect(url_for('home'))


    @app.route('/leads')
    @login_required
    @admin_required
    def leads():

        try:
            # Fetch all leads from the database, ordered by creation date (most recent first)
            leads_list = Lead.query.filter(db.func.lower(Lead.status) != 'converted').order_by(Lead.created_at.desc()).all()
        except Exception as e:
            leads_list = []
            app.logger.error(f'Error fetching leads: {e}')
            flash('An error occurred while fetching the leads. Please try again.', 'danger')
        
        # send the current time zone excluding the timezone info to the template to compare with the lead creation date
        return render_template("leads.html", title="Leads", leads=leads_list)


    @app.route('/leads/<int:id>/add_client', methods=['POST'])
    @login_required
    @admin_required
    def convert_lead(id):
        
        # find the lead by ID
        lead = Lead.query.get_or_404(id)
        # capture the company, phone, and address from the form submission
        company = request.form.get('company', 'N/A')
        phone = request.form.get('phone', 'N/A')
        address = request.form.get('address', 'N/A')
        
        default_password = generate_password()  # Generate a random password for the new client
        
        # validate duplicate email before creating a new client
        if User.query.filter_by(email=lead.email).first():
            flash('A client with this email already exists', 'danger')
            return redirect(url_for('leads'))
        
        # Create a new client from the lead
        try:
            # Create a new user for the client
            new_user = User(
                username=lead.name, 
                email=lead.email,
                role='client')
            # Set a default password for the new user
            new_user.set_password(default_password)
            
            # Create a new client associated with the user
            new_client = Client(
                name=lead.name, 
                company=company, 
                phone=phone, 
                address=address, 
                user=new_user)
            
            # add client and user to the session
            db.session.add_all([new_user, new_client])
            # update status of the lead to 'converted'
            lead.status = 'Converted'
            
            # commit the changes to the database
            db.session.commit()
            
            # Store the new password and client name in the session
            session['new_password'] = default_password
            session['reset_client_name'] = new_client.name
            session['modal_title'] = 'Lead Converted Successfully'
            
            flash('Client added successfully from lead', 'success')
            return redirect(url_for('clients'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while adding the client from lead. Please try again.', 'danger')
            app.logger.error(f'Error adding client from lead: {e}') 
            return redirect(url_for('leads'))
    
    
    
    # route to update the status of a lead to 'contacted' or 'not_interested'
    @app.route('/leads/<int:id>/update_status', methods=['POST'])
    @login_required
    @admin_required
    def update_lead_status(id):
        
        # find the lead by ID
        lead = Lead.query.get_or_404(id)
        
        # capture the new status from the form submission
        new_status = request.form.get('status')
        
        # use a list of valid statuses to validate the new status
        valid_statuses = ['New', 'Contacted', 'Dismissed']
        
        try:
            # validate the new status before updating the lead
            if new_status not in valid_statuses:
                flash('Invalid status value', 'danger')
                return redirect(url_for('leads'))
            else:
                # update the lead status and commit the changes to the database
                lead.status = new_status
                db.session.commit()
                flash(f'Lead status updated to {new_status}', 'success')
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating the lead status. Please try again.', 'danger')
            app.logger.error(f'Error updating lead status: {e}')
        
        return redirect(url_for('leads'))
            
        
        
    @app.route('/leads/<int:id>/delete', methods=['POST'])
    @login_required
    @admin_required
    def delete_lead(id):
        
        # Find the lead by ID
        lead = Lead.query.get_or_404(id)
        
        try:    
            # Delete the lead from the database
            db.session.delete(lead)
            db.session.commit()
            flash('Lead deleted successfully', 'success')
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while deleting the lead. Please try again.', 'danger')
            app.logger.error(f'Error deleting lead: {e}')
        return redirect(url_for('leads'))
    
    
    
    @app.route('/dashboard')
    @login_required
    def dashboard():
        # Variables to catch some statistics for the dashboard
        has_errors = False
        
        # Initialize the admin_stats dictionary with default values
        admin_stats ={
        'total_clients': None,
        'total_users': None,
        'new_clients_month': None,
        'pending_orders': None,
        'recent_activities': None
        }
        
        # Initialize the client_stats dictionary with default values
        client_stats = {
        'welcome_message': None,
        'my_company': None,
        'my_orders': None,
        }

        # if the current user is an admin
        if current_user.role == 'admin':

            # Get the total number of clients
            try:
                admin_stats['total_clients'] = Client.query.count()
            except Exception:
                has_errors = True
            
            # Get the total number of users
            try:
                admin_stats['total_users'] = User.query.count()
            except Exception:
                has_errors = True

            # Get the number of new clients added in the current month
            try:
                today = datetime.now()
                first_day_of_month = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
                admin_stats['new_clients_month'] = Client.query.filter(Client.created_at >= first_day_of_month).count()
            except Exception:
                has_errors = True
            
            # Get pending orders (as a badge  that mention is coming soon)
            try:
                pending_orders = Order.query.filter_by(status='Pending').count()
                admin_stats['pending_orders'] = pending_orders
            except Exception:
                has_errors = True

            # Get recent activities (last clients added)
            try:
                admin_stats['recent_activities'] = Client.query.order_by(Client.created_at.desc()).limit(5).all()
            except Exception:
                has_errors = True

        # if the current user is a client
        if current_user.role == 'client':

            # Get the welcome message for the client
            client_stats['welcome_message'] = f"Welcome back, {current_user.username}!"

            
            # Get the company name associated with the client
            try:
                client_profile = Client.query.filter_by(user_id=current_user.id).first()
                client_stats['my_company'] = client_profile.company if client_profile else None
            except Exception:
                has_errors = True
            
            # Get a summary of the client's orders
            try:
                client_orders = Order.query.filter_by(client_id=client_profile.id).order_by(Order.date_created.desc()).limit(3).all() if client_profile else []
                client_stats['my_orders'] = client_orders
            except Exception:
                has_errors = True
            

        return render_template("dashboard.html", title="Dashboard", admin_stats=admin_stats, client_stats=client_stats, has_errors=has_errors)


    @app.route('/clients', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def clients():
        # Handle form submission for adding a new client
        if request.method == 'POST':
            try:
                # handle form submission for adding a new client
                name = request.form.get('fullname')
                email = request.form.get('email')
                password = generate_password()  # Generate a random password for the new client
                company = request.form.get('company')
                phone = request.form.get('phone')
                address = request.form.get('address')

                if not name or not email or not password:
                    flash('Please fill in all required fields', 'danger')
                    return redirect(url_for('clients'))
                
                # Check if the username or email already exists
                if User.query.filter_by(email = email).first():
                    flash('Email already exists', 'danger')
                    return redirect(url_for('clients'))

                # Create a new user and client
                new_user = User(username=name, email=email, role='client')
                new_user.set_password(password)

                # Create a new client associated with the user
                new_client = Client(name=name, company=company, phone=phone, address=address, user=new_user)
                
                # Add the new user and client to the database and commit the changes
                db.session.add_all([new_user, new_client])
                db.session.commit()

                # Store the new password and client name in the session
                session['new_password'] = password
                session['reset_client_name'] = new_client.name 
                session['modal_title'] = 'Client Created Successfully' # variable to show the modal title
                
                #flash a success message and redirect to the clients page
                flash('Client added successfully', 'success')
                return redirect(url_for('clients'))
            except Exception as e:
                # rollback the session in case of an error
                db.session.rollback()
                flash('An error occurred while adding the client. Please try again.', 'danger')
                print(e)
                return redirect(url_for('clients'))
            
        # Render the clients page with the list of clients
        try:
            clients = Client.query.order_by(Client.created_at.desc()).all()
        except Exception as e:
            clients = []
            print(e)
            flash('An error occurred while fetching the clients. Please try again.', 'danger')
        return render_template("clients.html", title="Clients", clients=clients) 
    
    
    # Route to delete a client by ID
    @app.route('/clients/<int:id>/delete', methods=['POST'])
    @login_required
    @admin_required
    def delete_client(id):
        try:
            # Find the client by ID
            client = Client.query.get_or_404(id)
            user = client.user
            # Delete the associated user and client from the database
            db.session.delete(client)
            db.session.delete(user)
            db.session.commit()
            # flash a success message and redirect to the clients page
            flash('Client deleted successfully', 'success')
        except Exception as e:
            # rollback the session in case of an error
            db.session.rollback()
            flash('An error occurred while deleting the client. Please try again.', 'danger')
            print(e)
        return redirect(url_for('clients'))


    # Route to edit a client by ID
    @app.route('/clients/<int:id>/edit', methods=['POST'])
    @login_required
    @admin_required
    def edit_client(id):
        try:
            # Find the client by ID
            client = Client.query.get_or_404(id)

            # modify the client attributes based on the form data
            client.name = request.form.get('edit_name')
            client.user.username = client.name  # Update the username in the User model
            client.company = request.form.get('edit_company')
            client.phone = request.form.get('edit_phone')
            client.address = request.form.get('edit_address')

            db.session.commit()
            # flash a success message and redirect to the clients page
            flash('Client updated successfully', 'success')
        except Exception as e:
            # rollback the session in case of an error
            db.session.rollback()
            flash('An error occurred while updating the client. Please try again.', 'danger')
            print(e)

        return redirect(url_for('clients'))


    @app.route('/clients/<int:id>/reset_password', methods=['POST'])
    @login_required
    @admin_required
    def reset_client_pass(id):
         
        # find the client by ID
        client = Client.query.get_or_404(id)
        
        try:    
            # generate a random password using string and random modules
            new_password = generate_password()
            # set the new password for the client user
            client.user.set_password(new_password)
            db.session.commit()
            
            # save into cookie session the new password to show it
            session['new_password'] = new_password
            session['reset_client_name'] = client.name
            flash('Client password reset successfully', 'success')
        except Exception as e:
            # rollback the session in case of an error
            db.session.rollback()
            flash('An error occurred while resetting the client password. Please try again.', 'danger')
            print(e)    
            
        return redirect(url_for('clients'))


    @app.route('/profile', methods=['GET', 'POST'])
    @login_required
    def profile():
        if request.method == 'POST':
            # Handle form submission for editing the profile
            fullname = request.form.get('edit_fullname', ' ').strip()
            email = request.form.get('edit_email', '').strip().lower()
            phone = request.form.get('edit_phone')
            address = request.form.get('edit_address')
 
            # check if fullname is provided, if not, flash an error message
            if not fullname:
                flash('Full name is required', 'danger')
                return redirect(url_for('profile'))
            
            
            # check if the new email is already taken by another user
            if email:
                existing_user = User.query.filter_by(email=email).first()
                if existing_user and existing_user.id != current_user.id:
                    flash('Email already exists', 'danger')
                    return redirect(url_for('profile'))

            # use a try/except block to catch any database errors
            try:
                # if current user is admin
                if current_user.role == 'admin':
                    if email:
                        # update the current user's email
                        current_user.email = email
                        
                        
                    # update current user's full name
                    current_user.username = fullname
                

                # if current user is client
                if current_user.role == 'client':
                    # retrieve the client profile associated with the current user
                    client_profile = Client.query.filter_by(user_id=current_user.id).first()
                    if not client_profile:
                        flash('Client profile not found', 'danger')
                        return redirect(url_for('profile'))
                    
                    # update the client's phone and address
                    client_profile.phone = phone if phone else '-'
                    client_profile.address = address if address else '-'

                    # update the current user's full name
                    current_user.username = fullname            
                    current_user.client.name = fullname  # Update the name field in the User model for clients


                # commit the changes to the database
                db.session.commit()
                # flash a success message and redirect to the profile page
                flash('Profile updated successfully', 'success')

            except Exception as e:
                # rollback the session in case of an error
                db.session.rollback()
                flash(f'An error occurred while updating the profile: {str(e)}', 'danger')
                print(e)

            # return to the profile page
            return redirect(url_for('profile'))


        # get method to retrieve the current user's profile information
        client_profile = Client.query.filter_by(user_id=current_user.id).first()
        return render_template("settings.html", active_tab='profile', title="Profile", client_profile=client_profile)


    # settings route
    @app.route('/settings', methods=['GET', 'POST'])
    @login_required
    def settings():
        if request.method == 'POST':
            
            # capture the form type from the form submission to determine which settings are being updated
            form_type = request.form.get('form_type')
            
            if form_type == 'preferences':
                
                try:
                    # capture the base currency and default view from the form submission, with default values if not provided
                    dark_mode_value = request.form.get('dark_mode')
                    
                    if dark_mode_value == '1':
                        current_user.dark_mode = True
                    else:
                        current_user.dark_mode = False
                    
                    # capture the default view from the form submission, with a default value of 'dashboard' if not provided
                    default_view = request.form.get('default_view', 'dashboard')
                    
                    # whitelist for client
                    client_allowed_views = ['dashboard', 'products', 'orders']
                    
                    # if a client user is trying to set a default view that is not allowed, flash an error message and redirect to the settings page
                    if current_user.role != 'admin' and default_view not in client_allowed_views:
                        flash('Invalid default view for client', 'danger')
                        return redirect(url_for('settings'))
                    else:
                        # update the current user's default view
                        current_user.default_view = default_view
                    
                    # commit the changes to the database
                    db.session.commit()
                    flash('Preferences updated successfully', 'success')
                    return redirect(url_for('settings'))
                except Exception as e:
                    db.session.rollback()
                    flash(f'An error occurred while updating preferences: {str(e)}', 'danger')
                    print(e)
                    return redirect(url_for('settings'))
                    
            
            elif form_type == 'password_update':
                
                # capture the new password and confirm password from the form submission
                password = request.form.get('new_password')
                confirm_pass = request.form.get('password_confirm')
                
                # check if password or confirm password fields are filled, if so, check if they match
                if password or confirm_pass:
                    if not password or not confirm_pass:
                        flash('Please fill in both password fields', 'danger')
                        return redirect(url_for('settings'))
                    if password != confirm_pass:
                        flash('Passwords do not match', 'danger')
                        return redirect(url_for('settings'))
                    
                    # check if new password is the same as the current password, flash a warning message
                    if current_user.check_password(password):
                        flash('New password cannot be the same as the current password', 'warning')
                        return redirect(url_for('settings'))
                    
                    try:
                        # update the current user's password
                        current_user.set_password(password)
                        db.session.commit()
                        flash('Password updated successfully', 'success')
                        return redirect(url_for('settings'))
                    except Exception as e:
                        db.session.rollback()
                        flash(f'An error occurred while updating the password: {str(e)}', 'danger')
                        print(e)
                        return redirect(url_for('settings'))    
        
        client_profile = Client.query.filter_by(user_id=current_user.id).first()
        return render_template("settings.html", active_tab='settings', title="Settings", client_profile=client_profile)



    # create a route to manage asynchronous switch-toggle for dark mode preference
    @app.route('/update_theme', methods=['POST'])
    @login_required
    def update_theme():
        
        # get the JSON data from the request
        data = request.get_json()
        
        # get the dark mode preference from the JSON data
        is_dark = data.get('dark_mode')
        
        if is_dark is not None:
            try:
                # update the current user's dark mode preference based on the received data
                current_user.dark_mode = is_dark
                db.session.commit()
                return jsonify({'success': True, 'message': 'Theme updated successfully'})
            except Exception as e:
                # rollback the session in case of an error
                db.session.rollback()
                app.logger.error(f'Error updating theme: {e}')
                return jsonify({'success': False, 'message': 'An error occurred while updating the theme'}), 500
        
        # fallback response if dark mode preference is not provided in the request
        return jsonify({'success': False, 'message': 'Invalid request data'}), 400



    @app.route('/products', methods=['GET', 'POST'])
    @login_required
    def products():
        if request.method == 'POST':
            # Check if the current user has the 'admin' role before allowing them to add a product
            if current_user.role != 'admin':
                flash('You do not have permission to add products', 'danger')
                return redirect(url_for('products'))

            # Handle form submission for adding a new product
            product_name = request.form.get('product_name', '').strip()
            product_description = request.form.get('product_description', '').strip()
            product_price = request.form.get('product_price') or '0'
            product_stock = request.form.get('product_stock') or '0'
            # Validate the form data
            if not product_name or not product_price:
                flash('Product name and price are required', 'danger')
                return redirect(url_for('products'))

            # Validate that price and stock are non-negative numbers
            try:
                price = float(product_price)
                stock = int(product_stock)
                if price < 0 or stock < 0:
                    flash('Price and stock must be non-negative', 'danger')
                    return redirect(url_for('products'))
            except ValueError:
                flash('Invalid price or stock value', 'danger')
                return redirect(url_for('products'))

            # Use a try/except block to catch any database errors when adding the product
            try:
                # Create a new product instance (assuming you have a Product model)
                new_product = Product(
                    name=product_name, 
                    description=product_description if product_description else None, 
                    price=price, 
                    stock=stock
                )
                db.session.add(new_product)
                
                # Flush the session to get the new product ID before creating the movement stock record
                db.session.flush()
                
                # If the stock is greater than 0, create a new movement stock record for the initial stock
                if stock > 0:
                    new_movement = MovementStock(
                        product_id=new_product.id,
                        user_id=current_user.id,
                        type='initial',
                        quantity=stock,
                        note='Initial stock at product creation'
                    )
                    db.session.add(new_movement)

                # commit the changes to the database
                db.session.commit()
                flash('Product added successfully', 'success')
            except Exception as e:
                db.session.rollback()
                flash('An error occurred while adding the product. Please try again.', 'danger')
                print(e)

            return redirect(url_for('products'))

        # Render the products page with the list of products
        try:
            products_list = Product.query.filter_by(is_active=True).order_by(Product.created_at.desc()).all()
        except Exception as e:
            products_list = []
            print(e)
            flash('An error occurred while fetching the products. Please try again.', 'danger')
        return render_template("products.html", title="Products", products=products_list)   


    @app.route('/products/<int:id>/edit', methods=['POST'])
    @login_required
    @admin_required
    def edit_product(id):

        # Find the product by ID
        product = Product.query.get_or_404(id)

        try:

            # modify the product attributes based on the form data
            product.name = request.form.get('edit_product_name')
            product.description = request.form.get('edit_product_description')
            product.price = float(request.form.get('edit_product_price', 0))

            db.session.commit()
            # flash a success message and redirect to the products page
            flash('Product updated successfully', 'success')
        except Exception as e:
            # rollback the session in case of an error
            db.session.rollback()
            flash('An error occurred while updating the product. Please try again.', 'danger')
            print(e)

        return redirect(url_for('products'))


    @app.route('/products/<int:id>/delete', methods=['POST'])
    @login_required
    @admin_required
    def delete_product(id):
    
        # Find the product by ID
        product = Product.query.get_or_404(id)
        note = request.form.get('delete_note')  
        lost_stock = product.stock  # Capture the current stock before marking as inactive
        
        try:
            # Mark the product as inactive instead of deleting it
            product.is_active = False
            product.stock = 0  # Set stock to 0 when marking as inactive
            
            #create a movement stock record for the deletion action
            new_movement = MovementStock(
                product_id=product.id,
                user_id=current_user.id,
                type='delete',
                quantity=lost_stock,  # Record the stock that was lost due to deletion
                note= note if note else 'Product marked as inactive'
            )
            
            db.session.add(new_movement)
            db.session.commit()
            # flash a success message and redirect to the products page
            flash('Product deleted successfully', 'success')
        except Exception as e:
            # rollback the session in case of an error
            db.session.rollback()
            app.logger.error(f'Error deleting product: {e}')
            flash('An error ocurred while deleting the product. Please try again.', 'danger')

        return redirect(url_for('products'))
        
        
        
    @app.route('/products/<int:id>/buy', methods=['POST'])
    @login_required
    def buy_product(id):

        # Check if the current user has the 'client' role before allowing them to buy a product
        if current_user.role != 'client':
            flash('You do not have permission to buy products', 'danger')
            return redirect(url_for('products'))

        # verify if curent user has a client profile
        client = current_user.client
        if not client:
            flash('Client profile not found. Please contact support.', 'danger')
            return redirect(url_for('products'))

        # Find the product by ID and check if it is in stock
        product = Product.query.get_or_404(id)

        # capture quantity from the form, default to 1 if not provided
        try:
            quantity = int(request.form.get('quantity', 1))
        except ValueError:
            quantity = 1

        if quantity <= 0:
            flash('This product is currently out of stock.', 'danger')
            return redirect(url_for('products'))

        if quantity > product.stock:
            flash(f'Not enough stock available. Only {product.stock} units left.', 'danger')
            return redirect(url_for('products'))

        
        
        # Use a try/except block to catch any database errors when buying the product
        try:
            # calculate the total amount for the order based on the product price and quantity
            total_price = product.price * quantity

            # create a new order and order item
            new_order = Order(
                client_id=client.id,
                status='Pending',
                total_amount=total_price
            )
            # create a new order item for the product being purchased
            db.session.add(new_order)
            db.session.flush()  # Flush to get the new order ID

            # create a new order item for the product being purchased
            order_item = OrderItem(
                order_id=new_order.id,
                product_id=product.id,
                quantity=quantity,
                price=product.price
            )
            # add the order item to the session and commit the changes
            db.session.add(order_item)
            # reduce the stock of the product by the purchased quantity
            product.stock -= quantity
            # commit the changes to the database
            db.session.commit()
            flash('Product purchased successfully', 'success')
            # redirect to the orderds page to show the user's orders
            return redirect(url_for('orders'))
        except Exception as e:
            # rollback the session in case of an error
            db.session.rollback()
            flash('An error occurred while processing the purchase. Please try again.', 'danger')
            print(e)
            return redirect(url_for('products'))



    @app.route('/products/<int:id>/restock', methods=['POST'])
    @login_required
    @admin_required
    def restock_product(id):
        #find the product by ID
        product = Product.query.get_or_404(id)

        # capture the restock quantity from the form, default to 0 if not provided
        try:
            # Validate that the restock quantity is a non-negative integer
            restock_quantity = int(request.form.get('restock_quantity', 0))
            if restock_quantity <= 0:
                flash('Restock quantity must be a number greater than 0', 'danger')
                return redirect(url_for('products'))

            # Update the product stock by adding the restock quantity
            product.stock += restock_quantity

            # capture the note from the form, default to None if not provided
            note = request.form.get('restock_note', None)
            if not note:
                flash('Restock note is required', 'danger')
                return redirect(url_for('products'))

            # create a new movement stock record for the restock action
            new_movement = MovementStock(
                product_id=product.id,
                user_id=current_user.id,
                type='restock',
                quantity=restock_quantity,
                note=note
            )
            # add the new movement stock record to the session and commit the changes
            db.session.add(new_movement)
            db.session.commit()

            flash('Product restocked successfully', 'success')
            return redirect(url_for('products'))
        except ValueError:
            flash('Invalid restock quantity value', 'danger')
            return redirect(url_for('products'))
        
            

    @app.route('/orders')
    @login_required
    def orders():
        
        product_id = request.args.get('product_id')
        
        if product_id:
            # If a product_id is provided, filter the orders by that product
            orders_list = Order.query.join(OrderItem).filter(OrderItem.product_id == product_id).order_by(Order.date_created.desc()).all()
            return render_template("orders.html", title="Orders for Product", orders=orders_list)
        
        if current_user.role == 'admin':
            # If the user is an admin, fetch all orders
            all_orders = Order.query.order_by(Order.date_created.desc()).all()
            return render_template("orders.html", title="Manage Orders", orders=all_orders)
        else:
            # The client can only see their own orders
            client_orders = Order.query.filter_by(client_id=current_user.client.id).order_by(Order.date_created.desc()).all() if current_user.client else []
            return render_template("orders.html", title="My Orders", orders=client_orders)

    @app.route('/orders/<int:id>/update_status', methods=['POST'])
    @login_required
    @admin_required
    def update_order_status(id):
        # find the order by ID and update its status based on the form data
        order = Order.query.get_or_404(id)
        # capture the new status from the form data
        new_status = request.form.get('status')
        # create a list of valid statuses for the order
        valid_statuses = ['Pending', 'Processing', 'Completed', 'Cancelled']

        if new_status in valid_statuses:
            try:

                # lock the status when its cancelled or completed, so it cannot be changed again
                if order.status in ['Cancelled', 'Completed']:
                    flash(f'Order #{order.id} status cannot be changed as it is already {order.status}', 'danger')
                    return redirect(url_for('orders'))

                # refill the stock if the order is being cancelled
                if new_status == 'Cancelled' and order.status != 'Cancelled':
                    # refill the stock for each item in the order
                    for item in order.order_items:
                        # check if the product exists before updating the stock
                        if item.product:
                            # update the stock of the product by adding back the quantity from the order item
                            item.product.stock += item.quantity
                  
                order.status = new_status
                db.session.commit()
                flash(f'Order #{order.id} status updated to {new_status}', 'success')
            except Exception as e:
                db.session.rollback()
                # new way to see error in the logs, instead of printing it to the console
                app.logger.error(f'Error updating order status: {e}')
                flash('An error occurred while updating the order status. Please try again.', 'danger')
        else:
            flash('Invalid status value', 'danger')

        return redirect(url_for('orders'))



    @app.route('/orders/<int:id>/cancel', methods=['POST'])
    @login_required
    def cancel_order(id):
        # find the order by ID
        order = Order.query.get_or_404(id)

        # check if the current user is allowed to cancel this order
        if current_user.role == 'client':
            if not current_user.client or order.client_id != current_user.client.id:
                flash('You do not have permission to cancel this order', 'danger')
                return redirect(url_for('orders'))
        
        # check if the order is in pending status, otherwise it cant be cancelled
        if order.status != 'Pending':
            flash(f'Order #{order.id} cannot be cancelled as it is currently {order.status}', 'danger')
            return redirect(url_for('orders'))

        try:
            # refill the stock for each item in the order
            for item in order.order_items:
                if item.product:
                    item.product.stock += item.quantity

            # update the order status to 'Cancelled'
            order.status = 'Cancelled'
            db.session.commit()
            flash(f'Order #{order.id} has been cancelled successfully', 'success')
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'Error cancelling order: {e}')
            flash('An error occurred while cancelling the order. Please try again.', 'danger')

        return redirect(url_for('orders'))
    

    @app.route('/orders/<int:id>/invoice')
    @login_required
    def view_invoice(id):
        try:
            order = Order.query.get_or_404(id)
            # Check if the current user is allowed to view this invoice
            if current_user.role == 'client':
                if not current_user.client or order.client_id != current_user.client.id:
                    flash('You do not have permission to view this invoice', 'danger')
                    return redirect(url_for('orders'))

            # Check if the order has an complete status before allowing the invoice to be viewed
            if order.status != 'Completed':
                flash('Invoice can only be viewed for completed orders', 'danger')
                return redirect(url_for('orders'))

            # Render the invoice template with the order data
            return render_template('invoice.html',title=f'Invoice #{order.id}', order=order)

        except Exception as e:
            app.logger.error(f'Error viewing invoice: {e}')
            flash('An error occurred while viewing the invoice. Please try again.', 'danger')
            return redirect(url_for('orders'))


    @app.route('/movements')
    @login_required
    @admin_required
    def movements():
        # capture the product_id from the query parameters, if provided
        product_id = request.args.get('product_id')

        try:
            # if a product_id is provided, filter the movements by that product
            if product_id:
                movements_list = MovementStock.query.filter_by(product_id=product_id).order_by(MovementStock.created_at.desc()).all()
            else:
                # otherwise (global view), fetch all movements
                movements_list = MovementStock.query.order_by(MovementStock.created_at.desc()).all()
        except Exception as e:
            movements_list = []
            app.logger.error(f'Error fetching movements: {e}')
            flash('An error occurred while fetching the movements. Please try again.', 'danger')
            
        return render_template("movements.html", title="Stock Movements", movements=movements_list) 
        

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        # If the user is already authenticated, redirect them to the dashboard
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        
        if request.method == 'POST':
            
            email = request.form.get('email')
            password = request.form.get('password')
            # capture checkbox value for "remember me" functionality
            remember_me = True if request.form.get('remember') == 'on' else False
            
            try:
                # Query the user from the database based on the provided email
                user = User.query.filter_by(email=email).first()

                # Check if the username and password are correct
                if user and user.check_password(password):
                    # pass the status of remember check as a remember argument to the login_user function,
                    # so the user can stay logged in across sessions if they choose to
                    login_user(user, remember=remember_me)
                    return redirect(url_for(user.default_view))  # Redirect to the user's default view (dashboard or orders)
                else:
                    flash('Invalid email or password', 'danger')
                    return redirect(url_for('login'))
            except Exception as e:
                flash('An error occurred while logging in. Please try again.', 'danger')
                print(e)
                return redirect(url_for('login'))

        # Render the login page for GET requests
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
