from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, current_app
from flask_login import login_required, current_user
from functools import wraps
from sqlalchemy import or_, and_, func, desc
from datetime import datetime, date, timedelta
import os
import uuid

from app import db
from app.models import User, Bank, Mortgage, CustomerPersonal, CustomerEmployment, Property, PropertyImage, PropertyAmenity, Amenity, Category, Type, Transaction
from . import customer_bp

def customer_required(f):
    """Decorator to require customer role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 4:  # Customer role
            flash('Access denied. Customer access required.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@customer_bp.route('/dashboard')
@login_required
@customer_required
def dashboard():
    """Customer dashboard"""
    # Get customer personal info
    customer_personal = CustomerPersonal.query.filter_by(user_id=current_user.id).first()
    
    # Get customer employment info
    customer_employment = CustomerEmployment.query.filter_by(user_id=current_user.id).first()
    
    # Get customer's mortgage applications
    mortgages = Mortgage.query.filter_by(user_id=current_user.id).order_by(Mortgage.created_at.desc()).all()
    
    # Get recent properties (for recommendations)
    recent_properties = Property.query.filter_by(status='available').order_by(Property.created_at.desc()).limit(6).all()
    
    # Get statistics
    total_applications = len(mortgages)
    pending_applications = len([m for m in mortgages if m.status == 'pending'])
    approved_applications = len([m for m in mortgages if m.status == 'approved'])
    
    stats = {
        'total_applications': total_applications,
        'pending_applications': pending_applications,
        'approved_applications': approved_applications
    }
    
    return render_template('customer/dashboard.html',
                         customer_personal=customer_personal,
                         customer_employment=customer_employment,
                         mortgages=mortgages,
                         recent_properties=recent_properties,
                         stats=stats)

@customer_bp.route('/properties')
@login_required
@customer_required
def properties():
    """Browse properties"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    category_id = request.args.get('category', '')
    type_id = request.args.get('type', '')
    min_price = request.args.get('min_price', '')
    max_price = request.args.get('max_price', '')
    min_bedrooms = request.args.get('min_bedrooms', '')
    min_bathrooms = request.args.get('min_bathrooms', '')
    
    # Build query
    query = Property.query.filter_by(status='available')
    
    if search:
        query = query.filter(
            or_(
                Property.title.contains(search),
                Property.name.contains(search),
                Property.location.contains(search),
                Property.address.contains(search)
            )
        )
    
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    if type_id:
        query = query.filter_by(type_id=type_id)
    
    if min_price:
        # Get properties with price >= min_price
        query = query.join(Property.prices).filter(Property.prices.any(amount >= float(min_price)))
    
    if max_price:
        # Get properties with price <= max_price
        query = query.join(Property.prices).filter(Property.prices.any(amount <= float(max_price)))
    
    if min_bedrooms:
        query = query.filter(Property.bedrooms >= int(min_bedrooms))
    
    if min_bathrooms:
        query = query.filter(Property.bathrooms >= int(min_bathrooms))
    
    properties = query.order_by(Property.created_at.desc()).paginate(
        page=page, per_page=12, error_out=False
    )
    
    # Get filter options
    categories = Category.query.all()
    types = Type.query.all()
    
    return render_template('customer/properties/index.html',
                         properties=properties,
                         categories=categories,
                         types=types,
                         search=search,
                         category_id=category_id,
                         type_id=type_id,
                         min_price=min_price,
                         max_price=max_price,
                         min_bedrooms=min_bedrooms,
                         min_bathrooms=min_bathrooms)

@customer_bp.route('/properties/<int:property_id>')
@login_required
@customer_required
def property_detail(property_id):
    """View property details"""
    property = Property.query.get_or_404(property_id)
    
    # Get property amenities
    amenities = db.session.query(Amenity).join(PropertyAmenity).filter(
        PropertyAmenity.property_id == property_id
    ).all()
    
    # Get related properties
    related_properties = Property.query.filter(
        and_(
            Property.category_id == property.category_id,
            Property.id != property_id,
            Property.status == 'available'
        )
    ).limit(4).all()
    
    # Check if user has applied for mortgage on this property
    existing_mortgage = Mortgage.query.filter_by(
        user_id=current_user.id,
        property_id=property_id
    ).first()
    
    # Check if user has already purchased this property
    existing_transaction = Transaction.query.filter_by(
        user_id=current_user.id,
        property_id=property_id
    ).first()
    
    return render_template('customer/properties/detail.html',
                         property=property,
                         amenities=amenities,
                         related_properties=related_properties,
                         existing_mortgage=existing_mortgage,
                         existing_transaction=existing_transaction)

@customer_bp.route('/mortgages')
@login_required
@customer_required
def mortgages():
    """View mortgage applications"""
    mortgages = Mortgage.query.filter_by(user_id=current_user.id).order_by(Mortgage.created_at.desc()).all()
    
    return render_template('customer/mortgages/index.html', mortgages=mortgages)

@customer_bp.route('/mortgages/apply/<int:property_id>')
@login_required
@customer_required
def apply_mortgage(property_id):
    """Apply for mortgage on a property"""
    property = Property.query.get_or_404(property_id)
    
    # Check if user already has an application for this property
    existing_mortgage = Mortgage.query.filter_by(
        user_id=current_user.id,
        property_id=property_id
    ).first()
    
    if existing_mortgage:
        flash('You have already applied for a mortgage on this property.', 'info')
        return redirect(url_for('customer.mortgage_detail', mortgage_id=existing_mortgage.id))
    
    # Get customer personal and employment info
    customer_personal = CustomerPersonal.query.filter_by(user_id=current_user.id).first()
    customer_employment = CustomerEmployment.query.filter_by(user_id=current_user.id).first()
    
    # Get banks
    banks = Bank.query.all()
    
    return render_template('customer/mortgages/apply.html',
                         property=property,
                         customer_personal=customer_personal,
                         customer_employment=customer_employment,
                         banks=banks)

@customer_bp.route('/mortgages/apply/<int:property_id>', methods=['POST'])
@login_required
@customer_required
def submit_mortgage_application(property_id):
    """Submit mortgage application"""
    property = Property.query.get_or_404(property_id)
    
    # Check if user already has an application for this property
    existing_mortgage = Mortgage.query.filter_by(
        user_id=current_user.id,
        property_id=property_id
    ).first()
    
    if existing_mortgage:
        flash('You have already applied for a mortgage on this property.', 'info')
        return redirect(url_for('customer.mortgage_detail', mortgage_id=existing_mortgage.id))
    
    try:
        # Get form data
        bank_id = request.form.get('bank_id')
        loan_term = int(request.form.get('loan_term'))
        credit_score = int(request.form.get('credit_score'))
        
        # Get property price
        property_price = property.get_current_price()
        
        # Create mortgage application
        mortgage = Mortgage(
            bank_id=bank_id,
            user_id=current_user.id,
            property_id=property_id,
            loan_term=loan_term,
            credit_score=credit_score,
            amount=property_price,
            status='pending'
        )
        
        db.session.add(mortgage)
        db.session.commit()
        
        flash('Mortgage application submitted successfully!', 'success')
        return redirect(url_for('customer.mortgage_detail', mortgage_id=mortgage.id))
        
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while submitting your application. Please try again.', 'error')
        return redirect(url_for('customer.apply_mortgage', property_id=property_id))

@customer_bp.route('/mortgages/<int:mortgage_id>')
@login_required
@customer_required
def mortgage_detail(mortgage_id):
    """View mortgage application details"""
    mortgage = Mortgage.query.filter_by(
        id=mortgage_id,
        user_id=current_user.id
    ).first_or_404()
    
    # Get property info
    property = Property.query.get(mortgage.property_id)
    
    # Get bank info
    bank = Bank.query.get(mortgage.bank_id)
    
    return render_template('customer/mortgages/detail.html',
                         mortgage=mortgage,
                         property=property,
                         bank=bank)

@customer_bp.route('/profile')
@login_required
@customer_required
def profile():
    """View and edit customer profile"""
    customer_personal = CustomerPersonal.query.filter_by(user_id=current_user.id).first()
    customer_employment = CustomerEmployment.query.filter_by(user_id=current_user.id).first()
    
    return render_template('customer/profile/index.html',
                         customer_personal=customer_personal,
                         customer_employment=customer_employment)

@customer_bp.route('/profile/personal', methods=['GET', 'POST'])
@login_required
@customer_required
def edit_personal_info():
    """Edit personal information"""
    customer_personal = CustomerPersonal.query.filter_by(user_id=current_user.id).first()
    
    if request.method == 'POST':
        try:
            if customer_personal:
                # Update existing record
                customer_personal.firstnames = request.form.get('firstnames')
                customer_personal.surname = request.form.get('surname')
                customer_personal.nationalid = request.form.get('nationalid')
                customer_personal.gender = request.form.get('gender')
                customer_personal.marital_status = request.form.get('marital_status')
                customer_personal.address = request.form.get('address')
                customer_personal.phone = request.form.get('phone')
                customer_personal.updated_at = datetime.utcnow()
            else:
                # Create new record
                customer_personal = CustomerPersonal(
                    user_id=current_user.id,
                    firstnames=request.form.get('firstnames'),
                    surname=request.form.get('surname'),
                    nationalid=request.form.get('nationalid'),
                    gender=request.form.get('gender'),
                    marital_status=request.form.get('marital_status'),
                    address=request.form.get('address'),
                    phone=request.form.get('phone')
                )
                db.session.add(customer_personal)
            
            db.session.commit()
            flash('Personal information updated successfully!', 'success')
            return redirect(url_for('customer.profile'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating your information. Please try again.', 'error')
    
    return render_template('customer/profile/personal.html', customer_personal=customer_personal)

@customer_bp.route('/profile/employment', methods=['GET', 'POST'])
@login_required
@customer_required
def edit_employment_info():
    """Edit employment information"""
    customer_employment = CustomerEmployment.query.filter_by(user_id=current_user.id).first()
    
    if request.method == 'POST':
        try:
            if customer_employment:
                # Update existing record
                customer_employment.position = request.form.get('position')
                customer_employment.company = request.form.get('company')
                customer_employment.income = float(request.form.get('income'))
                customer_employment.started_on = datetime.strptime(request.form.get('started_on'), '%Y-%m-%d').date()
                customer_employment.updated_at = datetime.utcnow()
            else:
                # Create new record
                customer_employment = CustomerEmployment(
                    user_id=current_user.id,
                    position=request.form.get('position'),
                    company=request.form.get('company'),
                    income=float(request.form.get('income')),
                    started_on=datetime.strptime(request.form.get('started_on'), '%Y-%m-%d').date()
                )
                db.session.add(customer_employment)
            
            db.session.commit()
            flash('Employment information updated successfully!', 'success')
            return redirect(url_for('customer.profile'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating your information. Please try again.', 'error')
    
    return render_template('customer/profile/employment.html', customer_employment=customer_employment)

@customer_bp.route('/properties/<int:property_id>/purchase')
@login_required
@customer_required
def purchase_property(property_id):
    """Purchase property directly with mobile money"""
    property = Property.query.get_or_404(property_id)
    
    # Check if property is available
    if property.status != 'available':
        flash('This property is no longer available for purchase.', 'error')
        return redirect(url_for('customer.property_detail', property_id=property_id))
    
    # Check if user already has a transaction for this property
    existing_transaction = Transaction.query.filter_by(
        user_id=current_user.id,
        property_id=property_id
    ).first()
    
    if existing_transaction:
        flash('You have already initiated a purchase for this property.', 'info')
        return redirect(url_for('customer.transaction_detail', transaction_id=existing_transaction.id))
    
    return render_template('customer/properties/purchase.html', property=property)

@customer_bp.route('/properties/<int:property_id>/purchase', methods=['POST'])
@login_required
@customer_required
def process_purchase(property_id):
    """Process direct property purchase"""
    property = Property.query.get_or_404(property_id)
    
    # Check if property is available
    if property.status != 'available':
        flash('This property is no longer available for purchase.', 'error')
        return redirect(url_for('customer.property_detail', property_id=property_id))
    
    # Check if user already has a transaction for this property
    existing_transaction = Transaction.query.filter_by(
        user_id=current_user.id,
        property_id=property_id
    ).first()
    
    if existing_transaction:
        flash('You have already initiated a purchase for this property.', 'info')
        return redirect(url_for('customer.transaction_detail', transaction_id=existing_transaction.id))
    
    try:
        # Get form data
        payment_method = request.form.get('payment_method')
        phone_number = request.form.get('phone_number')
        confirm_purchase = request.form.get('confirm_purchase')
        
        if confirm_purchase != 'yes':
            flash('You must confirm the purchase to proceed.', 'error')
            return redirect(url_for('customer.purchase_property', property_id=property_id))
        
        # Create transaction
        transaction = Transaction(
            user_id=current_user.id,
            property_id=property_id,
            amount=property.get_current_price(),
            method=payment_method,
            status='pending'
        )
        
        db.session.add(transaction)
        db.session.flush()  # Get the transaction ID
        
        # Simulate payment processing (in real app, this would integrate with mobile money APIs)
        # For demo purposes, we'll mark it as completed immediately
        transaction.status = 'completed'
        
        # Update property status to sold
        property.status = 'sold'
        
        # Credit agent balance (simplified - in real app, this might be handled differently)
        # For now, we'll just mark the transaction as completed
        
        db.session.commit()
        
        flash('Purchase completed successfully! The property is now yours.', 'success')
        return redirect(url_for('customer.transaction_detail', transaction_id=transaction.id))
        
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while processing your purchase. Please try again.', 'error')
        return redirect(url_for('customer.purchase_property', property_id=property_id))

@customer_bp.route('/transactions')
@login_required
@customer_required
def transactions():
    """View customer's purchase transactions"""
    transactions = Transaction.query.filter_by(user_id=current_user.id).order_by(Transaction.created_at.desc()).all()
    
    return render_template('customer/transactions/index.html', transactions=transactions)

@customer_bp.route('/transactions/<int:transaction_id>')
@login_required
@customer_required
def transaction_detail(transaction_id):
    """View transaction details"""
    transaction = Transaction.query.filter_by(
        id=transaction_id,
        user_id=current_user.id
    ).first_or_404()
    
    # Get property info
    property = Property.query.get(transaction.property_id)
    
    return render_template('customer/transactions/detail.html',
                         transaction=transaction,
                         property=property)
