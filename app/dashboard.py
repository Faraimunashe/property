from flask import Blueprint, render_template, redirect, url_for, flash, session, request
from flask_login import login_required, current_user
from app.models import User, Property, Transaction, Mortgage

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard - redirect to role-specific dashboard"""
    if current_user.is_admin():
        return redirect(url_for('dashboard.admin_dashboard'))
    elif current_user.is_agent():
        return redirect(url_for('dashboard.agent_dashboard'))
    elif current_user.is_bank():
        return redirect(url_for('dashboard.bank_dashboard'))
    elif current_user.is_customer():
        return redirect(url_for('dashboard.customer_dashboard'))
    else:
        flash('Invalid user role.', 'error')
        return redirect(url_for('auth.logout'))

@dashboard_bp.route('/admin/dashboard')
@login_required
def admin_dashboard():
    """Admin dashboard"""
    if not current_user.is_admin():
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('dashboard.dashboard'))
    
    # Get statistics
    total_users = User.query.count()
    total_properties = Property.query.count()
    total_transactions = Transaction.query.count()
    total_mortgages = Mortgage.query.count()
    
    context = {
        'total_users': total_users,
        'total_properties': total_properties,
        'total_transactions': total_transactions,
        'total_mortgages': total_mortgages
    }
    
    return render_template('admin/dashboard.html', **context)

@dashboard_bp.route('/agent/dashboard')
@login_required
def agent_dashboard():
    """Agent dashboard"""
    if not current_user.is_agent():
        flash('Access denied. Agent privileges required.', 'error')
        return redirect(url_for('dashboard.dashboard'))
    
    # Get agent's properties
    agent_properties = Property.query.filter_by(agent_id=current_user.agent.id).all()
    
    # Calculate total value
    total_value = sum(float(property.get_current_price()) for property in agent_properties)
    
    context = {
        'properties': agent_properties,
        'total_properties': len(agent_properties),
        'total_value': total_value
    }
    
    return render_template('agent/dashboard.html', **context)

@dashboard_bp.route('/bank/dashboard')
@login_required
def bank_dashboard():
    """Bank dashboard"""
    if not current_user.is_bank():
        flash('Access denied. Bank privileges required.', 'error')
        return redirect(url_for('dashboard.dashboard'))
    
    # Get bank's mortgage applications
    mortgage_applications = Mortgage.query.filter_by(bank_id=current_user.bank.id).all()
    
    context = {
        'mortgage_applications': mortgage_applications,
        'total_applications': len(mortgage_applications)
    }
    
    return render_template('bank/dashboard.html', **context)

@dashboard_bp.route('/customer/dashboard')
@login_required
def customer_dashboard():
    """Customer dashboard"""
    if not current_user.is_customer():
        flash('Access denied. Customer privileges required.', 'error')
        return redirect(url_for('dashboard.dashboard'))
    
    # Get customer's transactions and mortgage applications
    customer_transactions = Transaction.query.filter_by(user_id=current_user.id).all()
    customer_mortgages = Mortgage.query.filter_by(user_id=current_user.id).all()
    
    context = {
        'transactions': customer_transactions,
        'mortgages': customer_mortgages,
        'total_transactions': len(customer_transactions),
        'total_mortgages': len(customer_mortgages)
    }
    
    return render_template('customer/dashboard.html', **context)
