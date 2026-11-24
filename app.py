# AI Assistance & External Sources (CS50x Final Project)
# The architecture, database design, and core logic of Gekyume CRM are my own work.
# Following the CS50x Academic Honesty policy, I used Google Gemini and GitHub Copilot
# as learning tools, for debugging, and for a final code review.

# - Google Gemini: helped with Flask Application Factory structure, CSRF setup, SQLAlchemy
#   queries, Jinja macros, JavaScript fetch/DOM helpers, and Docker configuration.
# - GitHub Copilot: suggested using the secrets module, stricter price checks, IDOR
#   validation in orders, and helped spot a nested HTML form bug in leads.html.
# - UI References: adapted standard layouts from Bootstrap 5 docs and a Bootdey invoice card.

# Specific inline comments are placed next to each section where assistance was used.

from flask import Flask, jsonify, request, render_template, flash, redirect, session, url_for
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from dotenv import load_dotenv
import os
from extensions import db, login_manager, csrf
from models import User, Client, Product, Order, OrderItem, MovementStock, Lead
from datetime import datetime, timedelta
from helpers import generate_password, admin_required, timeago_filter


# AI assistance (Google Gemini): suggested the Application Factory pattern and 
# Flask-WTF CSRF protection to organize extensions and secure forms; 
# I structured create_app() and set up the modules.
def create_app():

    # Load environment variables
    load_dotenv()
    
    # Initialize Flask app
    app = Flask(__name__)
    app.secret_key = os.getenv("SECRET_KEY")

    # Database configuration
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///gekyume.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Session management configuration (30 days lifetime)
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)
    
    # Register custom Jinja filter for relative time formatting
    app.jinja_env.filters['timeago'] = timeago_filter    
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    # Configure login manager
    login_manager.login_view = 'login'
    login_manager.login_message = None

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    with app.app_context():
        # Initialize database tables
        db.create_all()

    @app.route('/')
    def home():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))   
        return render_template("home.html", title="Home")
    
    @app.route('/submit_lead', methods=['POST'])
    def submit_lead():
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')

        if not name or not email:
            flash('Please provide both name and email.', 'danger')
            return redirect(url_for('home'))
        
        try: 
            lead = Lead(name=name, email=email, message=message)
            db.session.add(lead)
            db.session.commit()
            
            if current_user.is_authenticated and current_user.role == 'admin':
                flash('Lead submitted successfully.', 'success')
                return redirect(url_for('leads'))
            else:
                flash('Thank you for your interest! We will get back to you soon.', 'success')
                return redirect(url_for('home'))
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'Error submitting lead: {e}')
            flash('An error occurred while submitting your lead. Please try again.', 'danger')
            
        return redirect(url_for('home'))

    @app.route('/leads')
    @login_required
    @admin_required
    def leads():
        try:
            # Fetch all non-converted leads ordered by creation date
            leads_list = Lead.query.filter(db.func.lower(Lead.status) != 'converted').order_by(Lead.created_at.desc()).all()
        except Exception as e:
            leads_list = []
            app.logger.error(f'Error fetching leads: {e}')
            flash('An error occurred while fetching the leads. Please try again.', 'danger')
        
        return render_template("leads.html", title="Leads", leads=leads_list)

    @app.route('/leads/<int:id>/add_client', methods=['POST'])
    @login_required
    @admin_required
    def convert_lead(id):
        lead = Lead.query.get_or_404(id)
        
        company = request.form.get('company', 'N/A')
        phone = request.form.get('phone', 'N/A')
        address = request.form.get('address', 'N/A')
        
        default_password = generate_password()
        
        # Prevent duplicate client accounts
        if User.query.filter_by(email=lead.email).first():
            flash('A client with this email already exists.', 'danger')
            return redirect(url_for('leads'))
        
        try:
            new_user = User(
                username=lead.name, 
                email=lead.email,
                role='client')
            new_user.set_password(default_password)
            
            new_client = Client(
                name=lead.name, 
                company=company, 
                phone=phone, 
                address=address, 
                user=new_user)
            
            db.session.add_all([new_user, new_client])
            lead.status = 'Converted'
            db.session.commit()
            
            # Store credentials temporarily to display in modal
            session['new_password'] = default_password
            session['reset_client_name'] = new_client.name
            session['modal_title'] = 'Lead Converted Successfully'
            
            flash('Client added successfully from lead.', 'success')
            return redirect(url_for('clients'))
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'Error converting lead to client: {e}')
            flash('An error occurred while converting the lead. Please try again.', 'danger')
            return redirect(url_for('leads'))
    
    @app.route('/leads/<int:id>/update_status', methods=['POST'])
    @login_required
    @admin_required
    def update_lead_status(id):
        lead = Lead.query.get_or_404(id)
        new_status = request.form.get('status')
        valid_statuses = ['New', 'Contacted', 'Dismissed']
        
        try:
            if new_status not in valid_statuses:
                flash('Invalid status value.', 'danger')
                return redirect(url_for('leads'))
                
            lead.status = new_status
            db.session.commit()
            flash(f'Lead status updated to {new_status}.', 'success')
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'Error updating lead status: {e}')
            flash('An error occurred while updating the lead status. Please try again.', 'danger')
        
        return redirect(url_for('leads'))
            
    @app.route('/leads/<int:id>/delete', methods=['POST'])
    @login_required
    @admin_required
    def delete_lead(id):
        lead = Lead.query.get_or_404(id)
        
        try:    
            db.session.delete(lead)
            db.session.commit()
            flash('Lead deleted successfully.', 'success')
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'Error deleting lead: {e}')
            flash('An error occurred while deleting the lead. Please try again.', 'danger')
            
        return redirect(url_for('leads'))
    
    @app.route('/dashboard')
    @login_required
    def dashboard():
        has_errors = False
        
        admin_stats = {
            'total_clients': None,
            'total_users': None,
            'new_clients_month': None,
            'pending_orders': None,
            'recent_activities': None
        }
        
        client_stats = {
            'welcome_message': None,
            'my_company': None,
            'my_orders': None,
        }

        if current_user.role == 'admin':
            try:
                admin_stats['total_clients'] = Client.query.count()
            except Exception as e:
                app.logger.error(f'Dashboard - Error fetching total clients: {e}')
                has_errors = True
            
            try:
                admin_stats['total_users'] = User.query.count()
            except Exception as e:
                app.logger.error(f'Dashboard - Error fetching total users: {e}')
                has_errors = True

            try:
                # AI assistance (Google Gemini): showed how to use datetime.replace() 
                # to calculate the first day of the current month; I wrote 
                # the SQLAlchemy count query for the admin KPI.
                today = datetime.now()
                first_day_of_month = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
                admin_stats['new_clients_month'] = Client.query.filter(Client.created_at >= first_day_of_month).count()
            except Exception as e:
                app.logger.error(f'Dashboard - Error fetching new clients: {e}')
                has_errors = True
            
            try:
                admin_stats['pending_orders'] = Order.query.filter_by(status='Pending').count()
            except Exception as e:
                app.logger.error(f'Dashboard - Error fetching pending orders: {e}')
                has_errors = True

            try:
                admin_stats['recent_activities'] = Client.query.order_by(Client.created_at.desc()).limit(5).all()
            except Exception as e:
                app.logger.error(f'Dashboard - Error fetching recent activities: {e}')
                has_errors = True

        if current_user.role == 'client':
            client_stats['welcome_message'] = f"Welcome back, {current_user.username}!"
            
            try:
                client_profile = Client.query.filter_by(user_id=current_user.id).first()
                client_stats['my_company'] = client_profile.company if client_profile else None
            except Exception as e:
                app.logger.error(f'Dashboard - Error fetching client company: {e}')
                has_errors = True
            
            try:
                client_orders = Order.query.filter_by(client_id=client_profile.id).order_by(Order.date_created.desc()).limit(3).all() if client_profile else []
                client_stats['my_orders'] = client_orders
            except Exception as e:
                app.logger.error(f'Dashboard - Error fetching client orders: {e}')
                has_errors = True
            
        return render_template("dashboard.html", title="Dashboard", admin_stats=admin_stats, client_stats=client_stats, has_errors=has_errors)

    @app.route('/clients', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def clients():
        if request.method == 'POST':
            try:
                name = request.form.get('fullname')
                email = request.form.get('email')
                password = generate_password()
                company = request.form.get('company')
                phone = request.form.get('phone')
                address = request.form.get('address')

                if not name or not email or not password:
                    flash('Please fill in all required fields.', 'danger')
                    return redirect(url_for('clients'))
                
                if User.query.filter_by(email=email).first():
                    flash('Email already exists.', 'danger')
                    return redirect(url_for('clients'))

                new_user = User(username=name, email=email, role='client')
                new_user.set_password(password)

                new_client = Client(name=name, company=company, phone=phone, address=address, user=new_user)
                
                db.session.add_all([new_user, new_client])
                db.session.commit()

                session['new_password'] = password
                session['reset_client_name'] = new_client.name 
                session['modal_title'] = 'Client Created Successfully'
                
                flash('Client added successfully.', 'success')
                return redirect(url_for('clients'))
            except Exception as e:
                db.session.rollback()
                app.logger.error(f'Error adding new client: {e}')
                flash('An error occurred while adding the client. Please try again.', 'danger')
                return redirect(url_for('clients'))
            
        try:
            clients_list = Client.query.order_by(Client.created_at.desc()).all()
        except Exception as e:
            clients_list = []
            app.logger.error(f'Error fetching clients: {e}')
            flash('An error occurred while fetching the clients. Please try again.', 'danger')
            
        return render_template("clients.html", title="Clients", clients=clients_list) 
    
    @app.route('/clients/<int:id>/delete', methods=['POST'])
    @login_required
    @admin_required
    def delete_client(id):

        client = Client.query.get_or_404(id)
        
        if client.orders:
            flash("Cannot delete this client because they have existing orders.", "warning")
            return redirect(url_for("clients"))

        try:
            user = client.user
            
            db.session.delete(client)
            db.session.delete(user)
            db.session.commit()
            
            flash('Client deleted successfully.', 'success')
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'Error deleting client: {e}')
            flash('An error occurred while deleting the client. Please try again.', 'danger')
            
        return redirect(url_for('clients'))


    @app.route('/clients/<int:id>/edit', methods=['POST'])
    @login_required
    @admin_required
    def edit_client(id):
        try:
            client = Client.query.get_or_404(id)

            new_email = request.form.get('edit_email', '').strip().lower()
            
            if new_email and new_email != client.user.email:
                existing_user = User.query.filter_by(email=new_email).first()
                if existing_user:
                    flash('Email already exists.', 'danger')
                    return redirect(url_for('clients'))
                client.user.email = new_email
                
            client.name = request.form.get('edit_name')
            client.user.username = client.name
            client.company = request.form.get('edit_company')
            client.phone = request.form.get('edit_phone')
            client.address = request.form.get('edit_address')

            db.session.commit()
            flash('Client updated successfully.', 'success')
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'Error editing client: {e}')
            flash('An error occurred while updating the client. Please try again.', 'danger')

        return redirect(url_for('clients'))

    @app.route('/clients/<int:id>/reset_password', methods=['POST'])
    @login_required
    @admin_required
    def reset_client_pass(id):
        client = Client.query.get_or_404(id)
        
        try:    
            new_password = generate_password()
            client.user.set_password(new_password)
            db.session.commit()
            
            session['new_password'] = new_password
            session['reset_client_name'] = client.name
            flash('Client password reset successfully.', 'success')
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'Error resetting client password: {e}')
            flash('An error occurred while resetting the client password. Please try again.', 'danger')
            
        return redirect(url_for('clients'))

    @app.route('/profile', methods=['GET', 'POST'])
    @login_required
    def profile():
        if request.method == 'POST':
            fullname = request.form.get('edit_fullname', ' ').strip()
            email = request.form.get('edit_email', '').strip().lower()
            phone = request.form.get('edit_phone')
            address = request.form.get('edit_address')
 
            if not fullname:
                flash('Full name is required.', 'danger')
                return redirect(url_for('profile'))
            
            if email:
                existing_user = User.query.filter_by(email=email).first()
                if existing_user and existing_user.id != current_user.id:
                    flash('Email already exists.', 'danger')
                    return redirect(url_for('profile'))

            try:
                if current_user.role == 'admin':
                    if email:
                        current_user.email = email
                    current_user.username = fullname

                if current_user.role == 'client':
                    client_profile = Client.query.filter_by(user_id=current_user.id).first()
                    if not client_profile:
                        flash('Client profile not found.', 'danger')
                        return redirect(url_for('profile'))
                    
                    client_profile.phone = phone if phone else '-'
                    client_profile.address = address if address else '-'

                    current_user.username = fullname            
                    current_user.client.name = fullname 

                db.session.commit()
                flash('Profile updated successfully.', 'success')
            except Exception as e:
                db.session.rollback()
                app.logger.error(f'Error updating profile: {e}')
                flash('An error occurred while updating the profile.', 'danger')

            return redirect(url_for('profile'))

        client_profile = Client.query.filter_by(user_id=current_user.id).first()
        return render_template("settings.html", active_tab='profile', title="Profile", client_profile=client_profile)

    @app.route('/settings', methods=['GET', 'POST'])
    @login_required
    def settings():
        if request.method == 'POST':
            form_type = request.form.get('form_type')
            
            if form_type == 'preferences':
                try:
                    dark_mode_value = request.form.get('dark_mode')
                    current_user.dark_mode = True if dark_mode_value == '1' else False
                    
                    default_view = request.form.get('default_view', 'dashboard')
                    client_allowed_views = ['dashboard', 'products', 'orders']
                    
                    if current_user.role != 'admin' and default_view not in client_allowed_views:
                        flash('Invalid default view for client.', 'danger')
                        return redirect(url_for('settings'))
                        
                    current_user.default_view = default_view
                    db.session.commit()
                    
                    flash('Preferences updated successfully.', 'success')
                    return redirect(url_for('settings'))
                except Exception as e:
                    db.session.rollback()
                    app.logger.error(f'Error updating preferences: {e}')
                    flash('An error occurred while updating preferences.', 'danger')
                    return redirect(url_for('settings'))
                    
            elif form_type == 'password_update':
                password = request.form.get('new_password')
                confirm_pass = request.form.get('password_confirm')
                
                if password or confirm_pass:
                    if not password or not confirm_pass:
                        flash('Please fill in both password fields.', 'danger')
                        return redirect(url_for('settings'))
                    if password != confirm_pass:
                        flash('Passwords do not match.', 'danger')
                        return redirect(url_for('settings'))
                    
                    if current_user.check_password(password):
                        flash('New password cannot be the same as the current password.', 'warning')
                        return redirect(url_for('settings'))
                    
                    try:
                        current_user.set_password(password)
                        db.session.commit()
                        flash('Password updated successfully.', 'success')
                        return redirect(url_for('settings'))
                    except Exception as e:
                        db.session.rollback()
                        app.logger.error(f'Error updating password: {e}')
                        flash('An error occurred while updating the password.', 'danger')
                        return redirect(url_for('settings'))    
        
        client_profile = Client.query.filter_by(user_id=current_user.id).first()
        return render_template("settings.html", active_tab='settings', title="Settings", client_profile=client_profile)

    # AI assistance (Google Gemini & GitHub Copilot): Gemini suggested a JSON API endpoint 
    # to sync theme preferences with JavaScript, and Copilot recommended silent=True 
    # to handle empty requests safely; I wrote the route and database update logic.
    @app.route('/update_theme', methods=['POST'])
    @login_required
    def update_theme():
        data = request.get_json(silent=True)

        if not data:
            return jsonify({'success': False, 'message': 'Invalid request data.'}), 400

        is_dark = data.get('dark_mode')
        
        if is_dark is not None:
            try:
                current_user.dark_mode = is_dark
                db.session.commit()
                return jsonify({'success': True, 'message': 'Theme updated successfully.'})
            except Exception as e:
                db.session.rollback()
                app.logger.error(f'Error updating theme via API: {e}')
                return jsonify({'success': False, 'message': 'An error occurred while updating the theme.'}), 500
        
        return jsonify({'success': False, 'message': 'Invalid request data.'}), 400

    @app.route('/products', methods=['GET', 'POST'])
    @login_required
    def products():
        if request.method == 'POST':
            if current_user.role != 'admin':
                flash('You do not have permission to add products.', 'danger')
                return redirect(url_for('products'))

            product_name = request.form.get('product_name', '').strip()
            product_description = request.form.get('product_description', '').strip()
            product_price = request.form.get('product_price') or '0'
            product_stock = request.form.get('product_stock') or '0'
            
            if not product_name or not product_price:
                flash('Product name and price are required.', 'danger')
                return redirect(url_for('products'))

            try:
                price = float(product_price)
                stock = int(product_stock)
                # AI assistance (GitHub Copilot): suggested making price validation stricter 
                # to reject zero values (price <= 0); I updated the backend checks.
                if price <= 0 or stock < 0:
                    flash('Price and stock must be positive values.', 'danger')
                    return redirect(url_for('products'))
            except ValueError:
                flash('Invalid price or stock value.', 'danger')
                return redirect(url_for('products'))

            try:
                new_product = Product(
                    name=product_name, 
                    description=product_description if product_description else None, 
                    price=price, 
                    stock=stock
                )
                db.session.add(new_product)
                # AI assistance (Google Gemini): explained how to use db.session.flush() to get 
                # the new IDs before committing; I wrote the database logic for stock movements and order items.
                db.session.flush()
                
                if stock > 0:
                    new_movement = MovementStock(
                        product_id=new_product.id,
                        user_id=current_user.id,
                        type='initial',
                        quantity=stock,
                        note='Initial stock at product creation'
                    )
                    db.session.add(new_movement)

                db.session.commit()
                flash('Product added successfully.', 'success')
            except Exception as e:
                db.session.rollback()
                app.logger.error(f'Error adding product: {e}')
                flash('An error occurred while adding the product. Please try again.', 'danger')

            return redirect(url_for('products'))

        try:
            products_list = Product.query.filter_by(is_active=True).order_by(Product.created_at.desc()).all()
        except Exception as e:
            products_list = []
            app.logger.error(f'Error fetching products: {e}')
            flash('An error occurred while fetching the products.', 'danger')
            
        return render_template("products.html", title="Products", products=products_list)   

    @app.route('/products/<int:id>/edit', methods=['POST'])
    @login_required
    @admin_required
    def edit_product(id):
        product = Product.query.get_or_404(id)

        try:
            product.name = request.form.get('edit_product_name')
            product.description = request.form.get('edit_product_description')
            price_value = float(request.form.get('edit_product_price', '0'))

            # AI assistance (GitHub Copilot): suggested making price validation stricter 
            # to reject zero values (price <= 0); I updated the backend checks.
            if price_value <= 0:
                flash('Price must be a positive value.', 'danger')
                return redirect(url_for('products'))

            product.price = price_value

            db.session.commit()
            flash('Product updated successfully.', 'success')
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'Error editing product: {e}')
            flash('An error occurred while updating the product. Please try again.', 'danger')

        return redirect(url_for('products'))

    @app.route('/products/<int:id>/delete', methods=['POST'])
    @login_required
    @admin_required
    def delete_product(id):
        product = Product.query.get_or_404(id)
        note = request.form.get('delete_note')  
        lost_stock = product.stock
        
        try:
            # Soft delete logic
            product.is_active = False
            product.stock = 0
            
            new_movement = MovementStock(
                product_id=product.id,
                user_id=current_user.id,
                type='delete',
                quantity=lost_stock,
                note= note if note else 'Product marked as inactive'
            )
            
            db.session.add(new_movement)
            db.session.commit()
            flash('Product deleted successfully.', 'success')
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'Error deleting product: {e}')
            flash('An error occurred while deleting the product. Please try again.', 'danger')

        return redirect(url_for('products'))
        
    @app.route('/products/<int:id>/buy', methods=['POST'])
    @login_required
    def buy_product(id):
        if current_user.role != 'client':
            flash('You do not have permission to buy products.', 'danger')
            return redirect(url_for('products'))

        client = current_user.client
        if not client:
            flash('Client profile not found. Please contact support.', 'danger')
            return redirect(url_for('products'))

        product = Product.query.get_or_404(id)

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
        
        try:
            total_price = product.price * quantity

            new_order = Order(
                client_id=client.id,
                status='Pending',
                total_amount=total_price
            )
            
            db.session.add(new_order)
            # AI assistance (Google Gemini): explained how to use db.session.flush() to get 
            # the new IDs before committing; I wrote the database logic for stock movements and order items.
            db.session.flush()

            order_item = OrderItem(
                order_id=new_order.id,
                product_id=product.id,
                quantity=quantity,
                price=product.price
            )
            
            db.session.add(order_item)
            product.stock -= quantity
            db.session.commit()
            
            flash('Product purchased successfully.', 'success')
            return redirect(url_for('orders'))
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'Error processing purchase: {e}')
            flash('An error occurred while processing the purchase. Please try again.', 'danger')
            return redirect(url_for('products'))

    @app.route('/products/<int:id>/restock', methods=['POST'])
    @login_required
    @admin_required
    def restock_product(id):
        product = Product.query.get_or_404(id)

        try:
            restock_quantity = int(request.form.get('restock_quantity', 0))
            if restock_quantity <= 0:
                flash('Restock quantity must be a number greater than 0.', 'danger')
                return redirect(url_for('products'))

            product.stock += restock_quantity

            note = request.form.get('restock_note', None)
            if not note:
                flash('Restock note is required.', 'danger')
                return redirect(url_for('products'))

            new_movement = MovementStock(
                product_id=product.id,
                user_id=current_user.id,
                type='restock',
                quantity=restock_quantity,
                note=note
            )
            
            db.session.add(new_movement)
            db.session.commit()

            flash('Product restocked successfully.', 'success')
            return redirect(url_for('products'))
        except ValueError:
            flash('Invalid restock quantity value.', 'danger')
            return redirect(url_for('products'))
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'Error restocking product: {e}')
            flash('An error occurred while restocking the product.', 'danger')
            return redirect(url_for('products'))


    @app.route('/orders')
    @login_required
    def orders():
        product_id = request.args.get('product_id')

        # Base query for orders
        query = Order.query

        # Filter orders based on user role
        if current_user.role != 'admin':
            if current_user.client:
                query = query.filter_by(client_id=current_user.client.id)
            else:
                return render_template("orders.html", title="My Orders", orders=[])
        
        # Filter orders by product if product_id is provided
        # AI assistance (Google Gemini): explained SQLAlchemy join syntax for filtering 
        # between related tables; I implemented the dynamic product filter.
        if product_id:
            query = query.join(OrderItem).filter(OrderItem.product_id == product_id)
        
        # Fetch all orders ordered by creation date
        all_orders = query.order_by(Order.date_created.desc()).all()
        return render_template("orders.html", title="Orders" if current_user.role == 'admin' else "My Orders", orders=all_orders)


    @app.route('/orders/<int:id>/update_status', methods=['POST'])
    @login_required
    @admin_required
    def update_order_status(id):
        order = Order.query.get_or_404(id)
        new_status = request.form.get('status')
        valid_statuses = ['Pending', 'Processing', 'Completed', 'Cancelled']

        if new_status in valid_statuses:
            try:
                if order.status in ['Cancelled', 'Completed']:
                    flash(f'Order #{order.id} status cannot be changed as it is already {order.status}.', 'danger')
                    return redirect(url_for('orders'))

                if new_status == 'Cancelled' and order.status != 'Cancelled':
                    for item in order.order_items:
                        if item.product:
                            item.product.stock += item.quantity
                  
                order.status = new_status
                db.session.commit()
                flash(f'Order #{order.id} status updated to {new_status}.', 'success')
            except Exception as e:
                db.session.rollback()
                app.logger.error(f'Error updating order status: {e}')
                flash('An error occurred while updating the order status. Please try again.', 'danger')
        else:
            flash('Invalid status value.', 'danger')

        return redirect(url_for('orders'))

    @app.route('/orders/<int:id>/cancel', methods=['POST'])
    @login_required
    def cancel_order(id):
        order = Order.query.get_or_404(id)

        # AI assistance (GitHub Copilot): found an IDOR risk and suggested checking 
        # if the client profile exists and owns the order before allowing actions; 
        # I wrote the security checks.
        if current_user.role == 'client':
            if not current_user.client or order.client_id != current_user.client.id:
                flash('You do not have permission to cancel this order.', 'danger')
                return redirect(url_for('orders'))
        
        if order.status != 'Pending':
            flash(f'Order #{order.id} cannot be cancelled as it is currently {order.status}.', 'danger')
            return redirect(url_for('orders'))

        try:
            for item in order.order_items:
                if item.product:
                    item.product.stock += item.quantity

            order.status = 'Cancelled'
            db.session.commit()
            flash(f'Order #{order.id} has been cancelled successfully.', 'success')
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
            
            # AI assistance (GitHub Copilot): found an IDOR risk and suggested checking 
            # if the client profile exists and owns the order before allowing actions; 
            # I wrote the security checks.
            if current_user.role == 'client':
                if not current_user.client or order.client_id != current_user.client.id:
                    flash('You do not have permission to view this invoice.', 'danger')
                    return redirect(url_for('orders'))

            if order.status != 'Completed':
                flash('Invoice can only be viewed for completed orders.', 'danger')
                return redirect(url_for('orders'))

            return render_template('invoice.html', title=f'Invoice #{order.id}', order=order)

        except Exception as e:
            app.logger.error(f'Error viewing invoice: {e}')
            flash('An error occurred while viewing the invoice. Please try again.', 'danger')
            return redirect(url_for('orders'))

    @app.route('/movements')
    @login_required
    @admin_required
    def movements():
        product_id = request.args.get('product_id')

        try:
            if product_id:
                movements_list = MovementStock.query.filter_by(product_id=product_id).order_by(MovementStock.created_at.desc()).all()
            else:
                movements_list = MovementStock.query.order_by(MovementStock.created_at.desc()).all()
        except Exception as e:
            movements_list = []
            app.logger.error(f'Error fetching movements: {e}')
            flash('An error occurred while fetching the movements. Please try again.', 'danger')
            
        return render_template("movements.html", title="Stock Movements", movements=movements_list) 
        
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            remember_me = True if request.form.get('remember') == 'on' else False
            
            try:
                user = User.query.filter_by(email=email).first()

                if user and user.check_password(password):
                    login_user(user, remember=remember_me)
                    return redirect(url_for(user.default_view))
                else:
                    flash('Invalid email or password.', 'danger')
                    return redirect(url_for('login'))
            except Exception as e:
                app.logger.error(f'Error during login process: {e}')
                flash('An error occurred while logging in. Please try again.', 'danger')
                return redirect(url_for('login'))

        return render_template("login.html", title="Login")    
        
    @app.route('/logout')
    @login_required 
    def logout():
        logout_user()
        return redirect(url_for('login'))
        
    return app


if __name__ == '__main__':
        app = create_app()
        app.run(debug=True)