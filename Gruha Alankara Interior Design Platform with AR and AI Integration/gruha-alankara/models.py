"""
Gruha Alankara - Database Models
SQLAlchemy models for the application

Author: College Project
Version: 1.0
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

# Initialize SQLAlchemy
db = SQLAlchemy()


class User(db.Model):
    """
    User model for authentication
    
    Attributes:
        id (int): Primary key
        username (str): Unique username
        email (str): Unique email address
        password_hash (str): Hashed password
        created_at (datetime): Account creation timestamp
    """
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    
    # Relationships
    designs = db.relationship('Design', backref='user', lazy=True)
    bookings = db.relationship('Booking', backref='user', lazy=True)
    
    def set_password(self, password):
        """Hash and set the password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify the password"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def to_dict(self):
        """Convert user to dictionary"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }


class Design(db.Model):
    """
    Design model for storing interior design recommendations
    
    Attributes:
        id (int): Primary key
        user_id (int): Foreign key to User
        image_path (str): Path to uploaded image
        generated_style (str): AI-generated style
        ai_recommendation (str): AI recommendations (JSON)
        created_at (datetime): Creation timestamp
    """
    __tablename__ = 'designs'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    image_path = db.Column(db.String(500), nullable=False)
    generated_style = db.Column(db.String(100), nullable=True)
    ai_recommendation = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    
    def __repr__(self):
        return f'<Design {self.id}: {self.generated_style}>'
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'image_path': self.image_path,
            'generated_style': self.generated_style,
            'ai_recommendation': self.ai_recommendation,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }


class Furniture(db.Model):
    """
    Furniture model for available furniture items
    
    Attributes:
        id (int): Primary key
        name (str): Furniture name
        category (str): Furniture category
        color (str): Furniture color
        price (float): Furniture price
    """
    __tablename__ = 'furniture'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    color = db.Column(db.String(50), nullable=True)
    price = db.Column(db.Float, nullable=False)
    
    # Relationships
    bookings = db.relationship('Booking', backref='furniture', lazy=True)
    
    def __repr__(self):
        return f'<Furniture {self.name}>'
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'color': self.color,
            'price': self.price
        }


class Booking(db.Model):
    """
    Booking model for furniture reservations
    
    Attributes:
        id (int): Primary key
        user_id (int): Foreign key to User
        furniture_id (int): Foreign key to Furniture
        booking_date (datetime): Date of booking
    """
    __tablename__ = 'bookings'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    furniture_id = db.Column(db.Integer, db.ForeignKey('furniture.id'), nullable=False)
    booking_date = db.Column(db.DateTime, default=datetime.now, nullable=False)
    
    def __repr__(self):
        return f'<Booking {self.id} - User {self.user_id} - Furniture {self.furniture_id}>'
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'furniture_id': self.furniture_id,
            'booking_date': self.booking_date.strftime('%Y-%m-%d %H:%M:%S')
        }


class DesignRecommendation(db.Model):
    """
    Model representing an interior design recommendation (legacy)
    
    Attributes:
        id (int): Primary key
        user_id (int): Foreign key to User
        image_name (str): Name of uploaded image
        upload_time (datetime): Timestamp of upload
        detected_room_type (str): Room type detected by AI
        suggested_design (str): AI-generated recommendations (JSON)
    """
    __tablename__ = 'design_recommendations'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    image_name = db.Column(db.String(255), nullable=False)
    upload_time = db.Column(db.DateTime, default=datetime.now, nullable=False)
    detected_room_type = db.Column(db.String(100), nullable=False)
    suggested_design = db.Column(db.Text, nullable=False)
    
    def __repr__(self):
        return f'<DesignRecommendation {self.id}: {self.detected_room_type}>'
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'image_name': self.image_name,
            'upload_time': self.upload_time.strftime('%Y-%m-%d %H:%M:%S'),
            'detected_room_type': self.detected_room_type,
            'suggested_design': self.suggested_design
        }


# ==================== CRUD TEST FUNCTIONS ====================

def test_crud_operations():
    """
    Test CRUD operations for all models
    """
    print("\n" + "="*50)
    print("Testing CRUD Operations")
    print("="*50)
    
    # CREATE - User
    print("\n1. Creating User...")
    test_user = User(username='testuser', email='test@example.com')
    test_user.set_password('testpass123')
    db.session.add(test_user)
    db.session.commit()
    print(f"   Created User: {test_user}")
    
    # READ - User
    print("\n2. Reading User...")
    user = User.query.filter_by(username='testuser').first()
    print(f"   Found User: {user.username}, Email: {user.email}")
    print(f"   Password verification: {user.check_password('testpass123')}")
    
    # UPDATE - User
    print("\n3. Updating User...")
    user.email = 'updated@example.com'
    db.session.commit()
    updated_user = User.query.filter_by(username='testuser').first()
    print(f"   Updated Email: {updated_user.email}")
    
    # CREATE - Design
    print("\n4. Creating Design...")
    test_design = Design(
        user_id=user.id,
        image_path='static/uploads/room_123.jpg',
        generated_style='Modern',
        ai_recommendation='{"color": "blue", "furniture": ["sofa", "table"]}'
    )
    db.session.add(test_design)
    db.session.commit()
    print(f"   Created Design: {test_design}")
    
    # READ - Design
    print("\n5. Reading Design...")
    design = Design.query.first()
    print(f"   Found Design: Style={design.generated_style}, Image={design.image_path}")
    
    # CREATE - Furniture
    print("\n6. Creating Furniture...")
    furniture_items = [
        Furniture(name='Modern Sofa', category='living_room', color='Gray', price=899.99),
        Furniture(name='Wooden Dining Table', category='dining_room', color='Brown', price=599.99),
        Furniture(name='Office Desk', category='office', color='White', price=349.99),
        Furniture(name='Bed Frame', category='bedroom', color='White', price=449.99),
        Furniture(name='Kitchen Cabinet', category='kitchen', color='White', price=799.99),
    ]
    for item in furniture_items:
        db.session.add(item)
    db.session.commit()
    print(f"   Created {len(furniture_items)} furniture items")
    
    # READ - Furniture
    print("\n7. Reading Furniture...")
    all_furniture = Furniture.query.all()
    for item in all_furniture:
        print(f"   - {item.name}: ${item.price} ({item.category})")
    
    # CREATE - Booking
    print("\n8. Creating Booking...")
    sofa = Furniture.query.filter_by(name='Modern Sofa').first()
    test_booking = Booking(
        user_id=user.id,
        furniture_id=sofa.id,
        booking_date=datetime.now()
    )
    db.session.add(test_booking)
    db.session.commit()
    print(f"   Created Booking: {test_booking}")
    
    # READ - Booking
    print("\n9. Reading Booking...")
    booking = Booking.query.first()
    print(f"   Found Booking: User={booking.user_id}, Furniture={booking.furniture_id}")
    
    # Test Relationships
    print("\n10. Testing Relationships...")
    print(f"    User's designs: {len(user.designs)}")
    print(f"    User's bookings: {len(user.bookings)}")
    print(f"    Furniture's bookings: {len(sofa.bookings)}")
    
    # DELETE - Booking
    print("\n11. Deleting Booking...")
    db.session.delete(booking)
    db.session.commit()
    print("    Booking deleted")
    
    # DELETE - Design
    print("\n12. Deleting Design...")
    db.session.delete(design)
    db.session.commit()
    print("    Design deleted")
    
    # DELETE - User (cascades to bookings)
    print("\n13. Deleting User...")
    db.session.delete(user)
    db.session.commit()
    print("    User deleted (cascaded to bookings)")
    
    # Clean up furniture
    print("\n14. Cleaning up furniture...")
    Furniture.query.delete()
    db.session.commit()
    print("    Furniture cleaned up")
    
    print("\n" + "="*50)
    print("All CRUD Tests Completed Successfully!")
    print("="*50 + "\n")


def seed_furniture():
    """Seed initial furniture data"""
    furniture_data = [
        # Living Room
        {'name': 'Modern Leather Sofa', 'category': 'living_room', 'color': 'Black', 'price': 1299.99},
        {'name': 'Fabric Sectional Sofa', 'category': 'living_room', 'color': 'Gray', 'price': 1599.99},
        {'name': 'Coffee Table Oak', 'category': 'living_room', 'color': 'Brown', 'price': 299.99},
        {'name': 'TV Stand Modern', 'category': 'living_room', 'color': 'White', 'price': 399.99},
        {'name': 'Armchair Comfort', 'category': 'living_room', 'color': 'Blue', 'price': 449.99},
        
        # Bedroom
        {'name': 'King Size Bed Frame', 'category': 'bedroom', 'color': 'White', 'price': 899.99},
        {'name': 'Nightstand Set', 'category': 'bedroom', 'color': 'Brown', 'price': 199.99},
        {'name': 'Dresser Wooden', 'category': 'bedroom', 'color': 'Oak', 'price': 599.99},
        {'name': 'Wardrobe Cabinet', 'category': 'bedroom', 'color': 'White', 'price': 799.99},
        
        # Dining Room
        {'name': 'Dining Table 6-Seater', 'category': 'dining_room', 'color': 'Mahogany', 'price': 899.99},
        {'name': 'Dining Chairs Set', 'category': 'dining_room', 'color': 'Black', 'price': 399.99},
        {'name': 'Sideboard Cabinet', 'category': 'dining_room', 'color': 'White', 'price': 499.99},
        
        # Kitchen
        {'name': 'Kitchen Island', 'category': 'kitchen', 'color': 'White', 'price': 699.99},
        {'name': 'Bar Stools Set', 'category': 'kitchen', 'color': 'Gray', 'price': 249.99},
        
        # Office
        {'name': 'Executive Desk', 'category': 'office', 'color': 'Brown', 'price': 549.99},
        {'name': 'Office Chair Ergonomic', 'category': 'office', 'color': 'Black', 'price': 299.99},
        {'name': 'Bookshelf Tall', 'category': 'office', 'color': 'Oak', 'price': 349.99},
        {'name': 'Filing Cabinet', 'category': 'office', 'color': 'Gray', 'price': 199.99},
    ]
    
    for item in furniture_data:
        furniture = Furniture(**item)
        db.session.add(furniture)
    
    db.session.commit()
    print(f"Seeded {len(furniture_data)} furniture items")


def get_all_furniture():
    """Get all furniture items"""
    return Furniture.query.all()


def get_furniture_by_category(category):
    """Get furniture by category"""
    return Furniture.query.filter_by(category=category).all()


def create_booking(user_id, furniture_id):
    """Create a new booking"""
    booking = Booking(user_id=user_id, furniture_id=furniture_id)
    db.session.add(booking)
    db.session.commit()
    return booking


def get_user_bookings(user_id):
    """Get all bookings for a user"""
    return Booking.query.filter_by(user_id=user_id).all()

