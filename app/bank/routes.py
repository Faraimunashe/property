from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from functools import wraps
from sqlalchemy import or_, and_, func, desc
from datetime import datetime, date, timedelta

from app import db
from app.models import User, Bank, Mortgage, CustomerPersonal, CustomerEmployment, Property, Transaction
from . import bank_bp

def bank_required(f):
    """Decorator to require bank role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 3:  # Bank role
            flash('Access denied. Bank access required.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@bank_bp.route('/dashboard')
@login_required
@bank_required
def dashboard():
    """Bank dashboard"""
    # Get bank info
    bank = Bank.query.filter_by(user_id=current_user.id).first()
    
    # Get mortgage statistics
    total_mortgages = Mortgage.query.count()
    pending_mortgages = Mortgage.query.filter_by(status='pending').count()
    approved_mortgages = Mortgage.query.filter_by(status='approved').count()
    rejected_mortgages = Mortgage.query.filter_by(status='rejected').count()
    
    # Get recent mortgages
    recent_mortgages = Mortgage.query.order_by(Mortgage.created_at.desc()).limit(5).all()
    
    # Get total loan amount
    total_loan_amount = db.session.query(func.sum(Mortgage.amount)).scalar() or 0
    
    stats = {
        'total_mortgages': total_mortgages,
        'pending_mortgages': pending_mortgages,
        'approved_mortgages': approved_mortgages,
        'rejected_mortgages': rejected_mortgages,
        'total_loan_amount': total_loan_amount
    }
    
    return render_template('bank/dashboard.html', 
                         bank=bank, 
                         stats=stats, 
                         recent_mortgages=recent_mortgages)

@bank_bp.route('/mortgages')
@login_required
@bank_required
def mortgages():
    """List all mortgages"""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    search = request.args.get('search', '')
    
    # Build query
    query = Mortgage.query
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    if search:
        query = query.join(User).filter(
            or_(
                User.name.contains(search),
                User.email.contains(search)
            )
        )
    
    mortgages = query.order_by(Mortgage.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('bank/mortgages/index.html', 
                         mortgages=mortgages, 
                         status_filter=status_filter, 
                         search=search)

@bank_bp.route('/mortgages/<int:mortgage_id>')
@login_required
@bank_required
def mortgage_detail(mortgage_id):
    """View mortgage details"""
    mortgage = Mortgage.query.get_or_404(mortgage_id)
    
    # Get customer personal info
    customer_personal = CustomerPersonal.query.filter_by(user_id=mortgage.user_id).first()
    
    # Get customer employment info
    customer_employment = CustomerEmployment.query.filter_by(user_id=mortgage.user_id).first()
    
    # Get property info
    property = Property.query.get(mortgage.property_id)
    
    return render_template('bank/mortgages/detail.html',
                         mortgage=mortgage,
                         customer_personal=customer_personal,
                         customer_employment=customer_employment,
                         property=property)

@bank_bp.route('/mortgages/<int:mortgage_id>/update-status', methods=['POST'])
@login_required
@bank_required
def update_mortgage_status(mortgage_id):
    """Update mortgage status"""
    mortgage = Mortgage.query.get_or_404(mortgage_id)
    
    new_status = request.form.get('status')
    if new_status in ['pending', 'approved', 'rejected']:
        mortgage.status = new_status
        mortgage.updated_at = datetime.utcnow()
        db.session.commit()
        
        flash(f'Mortgage status updated to {new_status.title()}', 'success')
    else:
        flash('Invalid status', 'error')
    
    return redirect(url_for('bank.mortgage_detail', mortgage_id=mortgage_id))

@bank_bp.route('/customers')
@login_required
@bank_required
def customers():
    """List all customers"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    # Build query
    query = User.query.filter_by(role=4)  # Customer role
    
    if search:
        query = query.filter(
            or_(
                User.name.contains(search),
                User.email.contains(search)
            )
        )
    
    customers = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('bank/customers/index.html', 
                         customers=customers, 
                         search=search)

@bank_bp.route('/customers/<int:customer_id>')
@login_required
@bank_required
def customer_detail(customer_id):
    """View customer details"""
    customer = User.query.get_or_404(customer_id)
    
    # Get customer personal info
    customer_personal = CustomerPersonal.query.filter_by(user_id=customer_id).first()
    
    # Get customer employment info
    customer_employment = CustomerEmployment.query.filter_by(user_id=customer_id).first()
    
    # Get customer's mortgages
    mortgages = Mortgage.query.filter_by(user_id=customer_id).order_by(Mortgage.created_at.desc()).all()
    
    return render_template('bank/customers/detail.html',
                         customer=customer,
                         customer_personal=customer_personal,
                         customer_employment=customer_employment,
                         mortgages=mortgages)
