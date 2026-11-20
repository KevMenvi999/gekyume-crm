# models to define the database structure and relationships

from extensions import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timezone

# Define the User model for the database
# AI assistance (Google Gemini): explained the syntax for integrating UserMixin 
# and creating OOP methods for password hashing; I implemented the logic in the User model.
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=False, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(50), nullable=False, default='client')
    created_at = db.Column(db.DateTime, default=db.func.now())
    
    # System settings for the user
    dark_mode = db.Column(db.Boolean, default=False, nullable=False)
    default_view = db.Column(db.String(20), default='dashboard')

    # Define a method to set the password hash
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    # Define a method to check the password against the hash
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


# Define the Client model for the database
class Client(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    company = db.Column(db.String(150), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    address = db.Column(db.String(250), nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.now(), nullable=False)
    # Define a relationship to the User model
    user = db.relationship('User',backref=db.backref('client', uselist=False))
    # Define a relationship to the Order model
    orders = db.relationship('Order', backref='client', lazy=True)

# Define product model for the database
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    stock = db.Column(db.Integer, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=db.func.now(), nullable=False)


# Define order model for the database
class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('client.id'), nullable=False)
    # automated values for order number and date
    date_created = db.Column(db.DateTime, default=db.func.now(), nullable=False)
    status = db.Column(db.String(50), nullable=False, default='Pending')
    total_amount = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    # define a relationship 1 to many with order items
    order_items = db.relationship('OrderItem', backref='order', lazy=True, cascade="all, delete-orphan")



# Define order item model for the database
class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    # price is stored at the time of order to avoid issues with price changes
    price = db.Column(db.Numeric(10, 2), nullable=False)
    # relationship to product table
    product = db.relationship('Product', backref='order_items')



# Define Movement_stock model for the database
class MovementStock(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    type = db.Column(db.String(50), nullable=False, default='restock')
    note = db.Column(db.String(250), nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.now(), nullable=False)

    product = db.relationship('Product', backref='stock_movements')
    user = db.relationship('User', backref='created_movements')
    
    
    
# Define Lead model for the database
class Lead(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), nullable=False, default='New')
    created_at = db.Column(db.DateTime, default=db.func.now(), nullable=False)
    updated_at = db.Column(db.DateTime, default=db.func.now(), onupdate=db.func.now(), nullable=False)
    
    # use a property to calculate the number of days since the lead was last updated
    # AI assistance (Google Gemini): suggested using a @property decorator to calculate days 
    # since creation for the custom timeago filter; I adapted the code to this model.
    @property
    def days_inactive(self):
        # if the lead has never been updated, return 0
        if not self.updated_at:
            return 0
        
        # calculate the number of days since the lead was last updated
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        
        # calculate the difference between now and the last updated time
        delta = now - self.updated_at
        
        # return the number of days as an integer
        return delta.days