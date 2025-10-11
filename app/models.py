from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
import datetime
from app import db
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
import json
import secrets
import hashlib

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(80), nullable=False)
    role = db.Column(db.Integer, nullable=False)  # 1-admin, 2-agent, 3-bank, 4-customer
    verified = db.Column(db.Boolean, default=False)
    email_verification_token = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    agent = db.relationship('Agent', backref='user', uselist=False, cascade='all, delete-orphan')
    bank = db.relationship('Bank', backref='user', uselist=False, cascade='all, delete-orphan')
    customer_personal = db.relationship('CustomerPersonal', backref='user', uselist=False, cascade='all, delete-orphan')
    customer_employment = db.relationship('CustomerEmployment', backref='user', uselist=False, cascade='all, delete-orphan')
    transactions = db.relationship('Transaction', backref='user', lazy='dynamic')
    mortgages = db.relationship('Mortgage', backref='user', lazy='dynamic')

    def __init__(self, email, password, name, role):
        self.email = email
        self.password = password
        self.name = name
        self.role = role
        self.verified = False
        self.email_verification_token = self.generate_verification_token()
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    def generate_verification_token(self):
        """Generate a secure verification token"""
        return secrets.token_urlsafe(32)

    def verify_email(self, token):
        """Verify email with provided token"""
        if self.email_verification_token == token:
            self.verified = True
            self.email_verification_token = None
            return True
        return False

    def is_admin(self):
        return self.role == 1
    
    def is_agent(self):
        return self.role == 2
    
    def is_bank(self):
        return self.role == 3
    
    def is_customer(self):
        return self.role == 4

class Agent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    fullname = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    balance = db.relationship('AgentBalance', backref='agent', uselist=False, cascade='all, delete-orphan')
    properties = db.relationship('Property', backref='agent', lazy='dynamic')

class AgentBalance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    agent_id = db.Column(db.Integer, db.ForeignKey('agent.id'), nullable=False)
    balance = db.Column(db.Numeric(10, 2), default=0.00)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Bank(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    mortgages = db.relationship('Mortgage', backref='bank', lazy='dynamic')

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    properties = db.relationship('Property', backref='category', lazy='dynamic')

class Type(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    properties = db.relationship('Property', backref='type', lazy='dynamic')

class Property(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    agent_id = db.Column(db.Integer, db.ForeignKey('agent.id'), nullable=False)
    type_id = db.Column(db.Integer, db.ForeignKey('type.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)  # Property title
    name = db.Column(db.String(100), nullable=False)  # Keep for backward compatibility
    location = db.Column(db.String(200), nullable=False)  # Property location
    address = db.Column(db.Text, nullable=False)  # Keep for backward compatibility
    bedrooms = db.Column(db.Integer, nullable=False)  # Number of bedrooms
    bathrooms = db.Column(db.Integer, nullable=False)
    area = db.Column(db.Numeric(8, 2), nullable=False)  # Area in square meters
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='available')  # 'available' or 'sold'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    property_amenities = db.relationship('PropertyAmenity', back_populates='property', lazy='dynamic', cascade='all, delete-orphan')
    prices = db.relationship('PropertyPrice', backref='property', lazy='dynamic', cascade='all, delete-orphan')
    images = db.relationship('PropertyImage', backref='property', lazy='dynamic', cascade='all, delete-orphan')
    transactions = db.relationship('Transaction', backref='property', lazy='dynamic')
    mortgages = db.relationship('Mortgage', backref='property', lazy='dynamic')

    def get_current_price(self):
        """Get the most recent price for this property"""
        latest_price = self.prices.order_by(PropertyPrice.created_at.desc()).first()
        return latest_price.amount if latest_price else 0

class Amenity(db.Model):
    """Property amenities that can be assigned to properties"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(50), nullable=True)  # e.g., 'indoor', 'outdoor', 'security', etc.
    icon = db.Column(db.String(50), nullable=True)  # FontAwesome icon class
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    property_amenities = db.relationship('PropertyAmenity', backref='amenity', lazy='dynamic')

    def __repr__(self):
        return f'<Amenity {self.name}>'

class PropertyAmenity(db.Model):
    """Junction table for property-amenity relationships"""
    id = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey('property.id'), nullable=False)
    amenity_id = db.Column(db.Integer, db.ForeignKey('amenity.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    property = db.relationship('Property', back_populates='property_amenities')

    def __repr__(self):
        return f'<PropertyAmenity {self.property_id}-{self.amenity_id}>'

class PropertyPrice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey('property.id'), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class PropertyImage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey('property.id'), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    property_id = db.Column(db.Integer, db.ForeignKey('property.id'), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    method = db.Column(db.String(50), nullable=False)  # 'paynow', 'ecocash', 'onemoney'
    status = db.Column(db.String(20), default='pending')  # 'pending', 'completed', 'failed'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    buyer = db.relationship('User', backref='transaction')

class Mortgage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bank_id = db.Column(db.Integer, db.ForeignKey('bank.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    property_id = db.Column(db.Integer, db.ForeignKey('property.id'), nullable=False)
    loan_term = db.Column(db.Integer, nullable=False)  # Loan term in months
    credit_score = db.Column(db.Integer, nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)  # Property price
    status = db.Column(db.String(20), default='pending')  # 'pending', 'approved', 'rejected'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class CustomerPersonal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    firstnames = db.Column(db.String(100), nullable=False)
    surname = db.Column(db.String(100), nullable=False)
    nationalid = db.Column(db.String(20), nullable=False, unique=True)
    gender = db.Column(db.String(10), nullable=False)
    marital_status = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text, nullable=False)
    phone = db.Column(db.String(20), nullable=False)

class CustomerEmployment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    position = db.Column(db.String(100), nullable=False)
    started_on = db.Column(db.Date, nullable=False)
    ending_on = db.Column(db.Date, nullable=True)  # Nullable for current employment
    income = db.Column(db.Numeric(10, 2), nullable=False)
    company = db.Column(db.String(100), nullable=False)
    other_income_sources = db.Column(db.Text, nullable=True)  # JSON string
    proof_of_income_file = db.Column(db.String(255), nullable=True)

    def get_other_income_sources(self):
        """Parse JSON string to return list of other income sources"""
        if self.other_income_sources:
            try:
                return json.loads(self.other_income_sources)
            except json.JSONDecodeError:
                return []
        return []

    def set_other_income_sources(self, sources_list):
        """Convert list to JSON string for storage"""
        if sources_list:
            self.other_income_sources = json.dumps(sources_list)
        else:
            self.other_income_sources = None

# ML Integration Models
class PropertyFeatures(db.Model):
    """Detailed property features for ML model"""
    id = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey('property.id'), nullable=False)
    age = db.Column(db.Integer, nullable=True)  # Property age in years
    condition_score = db.Column(db.Integer, nullable=True)  # 1-10 condition rating
    renovation_year = db.Column(db.Integer, nullable=True)  # Year of last renovation
    proximity_schools = db.Column(db.Float, nullable=True)  # Distance to schools in km
    proximity_hospitals = db.Column(db.Float, nullable=True)  # Distance to hospitals in km
    proximity_transport = db.Column(db.Float, nullable=True)  # Distance to transport in km
    neighborhood_rating = db.Column(db.Integer, nullable=True)  # 1-10 neighborhood rating
    market_condition = db.Column(db.Float, default=1.0)  # Market condition factor
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    property = db.relationship('Property', backref='features', uselist=False)

class MLPricePrediction(db.Model):
    """Store ML price predictions and actual outcomes"""
    id = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey('property.id'), nullable=False)
    predicted_price = db.Column(db.Numeric(10, 2), nullable=False)
    confidence_score = db.Column(db.Float, nullable=False)  # 0-1 confidence
    model_version = db.Column(db.String(50), nullable=False)
    features_used = db.Column(db.Text, nullable=True)  # JSON of features used
    actual_sale_price = db.Column(db.Numeric(10, 2), nullable=True)  # For training
    prediction_date = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    property = db.relationship('Property', backref='ml_predictions')


class WithdrawalRequest(db.Model):
    """Agent withdrawal requests"""
    id = db.Column(db.Integer, primary_key=True)
    agent_id = db.Column(db.Integer, db.ForeignKey('agent.id'), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(20), default='pending')  # 'pending', 'approved', 'rejected', 'completed'
    request_reason = db.Column(db.Text, nullable=True)
    admin_notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime, nullable=True)
    processed_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)

    # Relationships
    agent = db.relationship('Agent', backref='withdrawal_requests')
    processed_by_user = db.relationship('User', backref='processed_withdrawals')

