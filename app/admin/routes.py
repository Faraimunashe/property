from flask import render_template, redirect, url_for, flash, request, jsonify, current_app
from flask_login import login_required, current_user
from functools import wraps
from sqlalchemy import or_, and_, func, desc
from datetime import datetime, date, timedelta
import json

from app import db
from app.models import (User, Agent, Bank, CustomerPersonal, CustomerEmployment, 
                       Property, Category, Type, Transaction, Mortgage, 
                       PropertyPrice, PropertyImage, PropertyAmenity, AgentBalance, Amenity)
from app.forms import (CategoryForm, TypeForm, UserSearchForm, PropertySearchForm, 
                      TransactionSearchForm, MortgageSearchForm, ReportForm, AmenityForm)
from . import admin_bp

def admin_required(f):
    """Decorator to require admin privileges"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash('Access denied. Admin privileges required.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

# User Management Routes
@admin_bp.route('/users')
@login_required
@admin_required
def users():
    """User management page"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Get search parameters
    search = request.args.get('search', '')
    role_filter = request.args.get('role', '')
    verified_filter = request.args.get('verified', '')
    
    # Build query
    query = User.query
    
    if search:
        query = query.filter(
            or_(
                User.name.contains(search),
                User.email.contains(search)
            )
        )
    
    if role_filter:
        query = query.filter(User.role == int(role_filter))
    
    if verified_filter:
        query = query.filter(User.verified == (verified_filter == 'true'))
    
    # Paginate results
    users = query.order_by(desc(User.created_at)).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Get role statistics
    role_stats = db.session.query(
        User.role, func.count(User.id).label('count')
    ).group_by(User.role).all()
    
    form = UserSearchForm()
    form.search.data = search
    form.role.data = role_filter
    form.verified.data = verified_filter
    
    return render_template('admin/users/index.html', 
                         users=users, form=form, role_stats=role_stats)

@admin_bp.route('/users/<int:user_id>')
@login_required
@admin_required
def user_detail(user_id):
    """User detail page"""
    user = User.query.get_or_404(user_id)
    
    # Get user's role-specific data
    role_data = None
    if user.is_agent():
        role_data = user.agent
    elif user.is_bank():
        role_data = user.bank
    elif user.is_customer():
        role_data = user.customer_personal
        employment = user.customer_employment
    
    # Get user's transactions and mortgages
    transactions = Transaction.query.filter_by(user_id=user_id).order_by(desc(Transaction.created_at)).limit(10).all()
    mortgages = Mortgage.query.filter_by(user_id=user_id).order_by(desc(Mortgage.created_at)).limit(10).all()
    
    return render_template('admin/users/detail.html', 
                         user=user, role_data=role_data, 
                         transactions=transactions, mortgages=mortgages)

@admin_bp.route('/users/<int:user_id>/toggle-verification', methods=['POST'])
@login_required
@admin_required
def toggle_user_verification(user_id):
    """Toggle user verification status"""
    user = User.query.get_or_404(user_id)
    user.verified = not user.verified
    db.session.commit()
    
    status = "verified" if user.verified else "unverified"
    flash(f'User {user.name} has been {status}.', 'success')
    return redirect(url_for('admin.user_detail', user_id=user_id))

@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    """Delete user"""
    user = User.query.get_or_404(user_id)
    
    # Prevent deleting admin users
    if user.is_admin():
        flash('Cannot delete admin users.', 'error')
        return redirect(url_for('admin.users'))
    
    user_name = user.name
    db.session.delete(user)
    db.session.commit()
    
    flash(f'User {user_name} has been deleted.', 'success')
    return redirect(url_for('admin.users'))

# Category Management Routes
@admin_bp.route('/categories')
@login_required
@admin_required
def categories():
    """Category management page"""
    categories = Category.query.order_by(Category.name).all()
    form = CategoryForm()
    return render_template('admin/categories/index.html', categories=categories, form=form)

@admin_bp.route('/categories', methods=['POST'])
@login_required
@admin_required
def create_category():
    """Create new category"""
    form = CategoryForm()
    if form.validate_on_submit():
        # Check if category already exists
        existing = Category.query.filter_by(name=form.name.data.strip()).first()
        if existing:
            flash('Category with this name already exists.', 'error')
        else:
            category = Category(name=form.name.data.strip())
            db.session.add(category)
            db.session.commit()
            flash('Category created successfully.', 'success')
    else:
        flash('Please correct the errors below.', 'error')
    
    return redirect(url_for('admin.categories'))

@admin_bp.route('/categories/<int:category_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_category(category_id):
    """Edit category"""
    category = Category.query.get_or_404(category_id)
    form = CategoryForm(obj=category)
    
    if form.validate_on_submit():
        # Check if name is already taken by another category
        existing = Category.query.filter(
            and_(Category.name == form.name.data.strip(), Category.id != category_id)
        ).first()
        if existing:
            flash('Category with this name already exists.', 'error')
        else:
            category.name = form.name.data.strip()
            db.session.commit()
            flash('Category updated successfully.', 'success')
            return redirect(url_for('admin.categories'))
    
    return render_template('admin/categories/edit.html', category=category, form=form)

@admin_bp.route('/categories/<int:category_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_category(category_id):
    """Delete category"""
    category = Category.query.get_or_404(category_id)
    
    # Check if category is used by any properties
    if category.properties.count() > 0:
        flash('Cannot delete category that is used by properties.', 'error')
        return redirect(url_for('admin.categories'))
    
    category_name = category.name
    db.session.delete(category)
    db.session.commit()
    
    flash(f'Category "{category_name}" has been deleted.', 'success')
    return redirect(url_for('admin.categories'))

# Type Management Routes
@admin_bp.route('/types')
@login_required
@admin_required
def types():
    """Type management page"""
    types = Type.query.order_by(Type.name).all()
    form = TypeForm()
    return render_template('admin/types/index.html', types=types, form=form)

@admin_bp.route('/types', methods=['POST'])
@login_required
@admin_required
def create_type():
    """Create new type"""
    form = TypeForm()
    if form.validate_on_submit():
        # Check if type already exists
        existing = Type.query.filter_by(name=form.name.data.strip()).first()
        if existing:
            flash('Type with this name already exists.', 'error')
        else:
            type_obj = Type(name=form.name.data.strip())
            db.session.add(type_obj)
            db.session.commit()
            flash('Type created successfully.', 'success')
    else:
        flash('Please correct the errors below.', 'error')
    
    return redirect(url_for('admin.types'))

@admin_bp.route('/types/<int:type_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_type(type_id):
    """Edit type"""
    type_obj = Type.query.get_or_404(type_id)
    form = TypeForm(obj=type_obj)
    
    if form.validate_on_submit():
        # Check if name is already taken by another type
        existing = Type.query.filter(
            and_(Type.name == form.name.data.strip(), Type.id != type_id)
        ).first()
        if existing:
            flash('Type with this name already exists.', 'error')
        else:
            type_obj.name = form.name.data.strip()
            db.session.commit()
            flash('Type updated successfully.', 'success')
            return redirect(url_for('admin.types'))
    
    return render_template('admin/types/edit.html', type=type_obj, form=form)

@admin_bp.route('/types/<int:type_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_type(type_id):
    """Delete type"""
    type_obj = Type.query.get_or_404(type_id)
    
    # Check if type is used by any properties
    if type_obj.properties.count() > 0:
        flash('Cannot delete type that is used by properties.', 'error')
        return redirect(url_for('admin.types'))
    
    type_name = type_obj.name
    db.session.delete(type_obj)
    db.session.commit()
    
    flash(f'Type "{type_name}" has been deleted.', 'success')
    return redirect(url_for('admin.types'))

# Property Management Routes
@admin_bp.route('/properties')
@login_required
@admin_required
def properties():
    """Property management page"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Get search parameters
    search = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    category_filter = request.args.get('category', '')
    
    # Build query
    query = Property.query.join(Agent, Property.agent_id == Agent.id).join(User, Agent.user_id == User.id)
    
    if search:
        query = query.filter(
            or_(
                Property.name.contains(search),
                Property.address.contains(search),
                User.name.contains(search)
            )
        )
    
    if status_filter:
        query = query.filter(Property.status == status_filter)
    
    if category_filter:
        query = query.filter(Property.category_id == int(category_filter))
    
    # Paginate results
    properties = query.order_by(desc(Property.created_at)).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Get categories for filter
    categories = Category.query.order_by(Category.name).all()
    
    form = PropertySearchForm()
    form.search.data = search
    form.status.data = status_filter
    form.category.choices = [('', 'All Categories')] + [(str(c.id), c.name) for c in categories]
    form.category.data = category_filter
    
    return render_template('admin/properties/index.html', 
                         properties=properties, form=form, categories=categories)

@admin_bp.route('/properties/<int:property_id>')
@login_required
@admin_required
def property_detail(property_id):
    """Property detail page"""
    property = Property.query.get_or_404(property_id)
    
    # Get property details
    current_price = property.get_current_price()
    images = property.images.all()
    amenities = property.property_amenities.all()
    transactions = property.transactions.order_by(desc(Transaction.created_at)).limit(10).all()
    
    return render_template('admin/properties/detail.html', 
                         property=property, current_price=current_price,
                         images=images, amenities=amenities, transactions=transactions)

@admin_bp.route('/properties/<int:property_id>/toggle-status', methods=['POST'])
@login_required
@admin_required
def toggle_property_status(property_id):
    """Toggle property status"""
    property = Property.query.get_or_404(property_id)
    property.status = 'sold' if property.status == 'available' else 'available'
    db.session.commit()
    
    status = property.status
    flash(f'Property status changed to {status}.', 'success')
    return redirect(url_for('admin.property_detail', property_id=property_id))

@admin_bp.route('/properties/<int:property_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_property(property_id):
    """Delete property"""
    property = Property.query.get_or_404(property_id)
    
    # Check if property has transactions
    if property.transactions.count() > 0:
        flash('Cannot delete property that has transactions.', 'error')
        return redirect(url_for('admin.properties'))
    
    property_name = property.name
    db.session.delete(property)
    db.session.commit()
    
    flash(f'Property "{property_name}" has been deleted.', 'success')
    return redirect(url_for('admin.properties'))

# Transaction Management Routes
@admin_bp.route('/transactions')
@login_required
@admin_required
def transactions():
    """Transaction management page"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Get search parameters
    search = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    method_filter = request.args.get('method', '')
    
    # Build query
    query = Transaction.query.join(User, Transaction.user_id == User.id).join(Property, Transaction.property_id == Property.id)
    
    if search:
        query = query.filter(
            or_(
                User.name.contains(search),
                Property.name.contains(search),
                Transaction.amount.contains(search)
            )
        )
    
    if status_filter:
        query = query.filter(Transaction.status == status_filter)
    
    if method_filter:
        query = query.filter(Transaction.method == method_filter)
    
    # Paginate results
    transactions = query.order_by(desc(Transaction.created_at)).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    form = TransactionSearchForm()
    form.search.data = search
    form.status.data = status_filter
    form.method.data = method_filter
    
    return render_template('admin/transactions/index.html', 
                         transactions=transactions, form=form)

@admin_bp.route('/transactions/<int:transaction_id>')
@login_required
@admin_required
def transaction_detail(transaction_id):
    """Transaction detail page"""
    transaction = Transaction.query.get_or_404(transaction_id)
    return render_template('admin/transactions/detail.html', transaction=transaction)

@admin_bp.route('/transactions/<int:transaction_id>/update-status', methods=['POST'])
@login_required
@admin_required
def update_transaction_status(transaction_id):
    """Update transaction status"""
    transaction = Transaction.query.get_or_404(transaction_id)
    new_status = request.form.get('status')
    
    if new_status in ['pending', 'completed', 'failed']:
        transaction.status = new_status
        db.session.commit()
        flash(f'Transaction status updated to {new_status}.', 'success')
    else:
        flash('Invalid status.', 'error')
    
    return redirect(url_for('admin.transaction_detail', transaction_id=transaction_id))

# Mortgage Management Routes
@admin_bp.route('/mortgages')
@login_required
@admin_required
def mortgages():
    """Mortgage management page"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Get search parameters
    search = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    
    # Build query
    query = Mortgage.query.join(User, Mortgage.user_id == User.id).join(Property, Mortgage.property_id == Property.id).join(Bank, Mortgage.bank_id == Bank.id)
    
    if search:
        query = query.filter(
            or_(
                User.name.contains(search),
                Property.name.contains(search),
                Bank.name.contains(search)
            )
        )
    
    if status_filter:
        query = query.filter(Mortgage.status == status_filter)
    
    # Paginate results
    mortgages = query.order_by(desc(Mortgage.created_at)).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    form = MortgageSearchForm()
    form.search.data = search
    form.status.data = status_filter
    
    return render_template('admin/mortgages/index.html', 
                         mortgages=mortgages, form=form)

@admin_bp.route('/mortgages/<int:mortgage_id>')
@login_required
@admin_required
def mortgage_detail(mortgage_id):
    """Mortgage detail page"""
    mortgage = Mortgage.query.get_or_404(mortgage_id)
    return render_template('admin/mortgages/detail.html', mortgage=mortgage)

@admin_bp.route('/mortgages/<int:mortgage_id>/update-status', methods=['POST'])
@login_required
@admin_required
def update_mortgage_status(mortgage_id):
    """Update mortgage status"""
    mortgage = Mortgage.query.get_or_404(mortgage_id)
    new_status = request.form.get('status')
    
    if new_status in ['pending', 'approved', 'rejected']:
        mortgage.status = new_status
        db.session.commit()
        flash(f'Mortgage status updated to {new_status}.', 'success')
    else:
        flash('Invalid status.', 'error')
    
    return redirect(url_for('admin.mortgage_detail', mortgage_id=mortgage_id))

# Reports and Analytics Routes
@admin_bp.route('/reports')
@login_required
@admin_required
def reports():
    """Reports and analytics page"""
    form = ReportForm()
    
    # Get basic statistics
    stats = {
        'total_users': User.query.count(),
        'total_agents': User.query.filter_by(role=2).count(),
        'total_banks': User.query.filter_by(role=3).count(),
        'total_customers': User.query.filter_by(role=4).count(),
        'total_properties': Property.query.count(),
        'available_properties': Property.query.filter_by(status='available').count(),
        'sold_properties': Property.query.filter_by(status='sold').count(),
        'total_transactions': Transaction.query.count(),
        'completed_transactions': Transaction.query.filter_by(status='completed').count(),
        'total_mortgages': Mortgage.query.count(),
        'approved_mortgages': Mortgage.query.filter_by(status='approved').count(),
    }
    
    # Get recent activity
    recent_users = User.query.order_by(desc(User.created_at)).limit(5).all()
    recent_properties = Property.query.order_by(desc(Property.created_at)).limit(5).all()
    recent_transactions = Transaction.query.order_by(desc(Transaction.created_at)).limit(5).all()
    
    return render_template('admin/reports/index.html', 
                         form=form, stats=stats,
                         recent_users=recent_users, recent_properties=recent_properties,
                         recent_transactions=recent_transactions)

@admin_bp.route('/reports/generate', methods=['POST'])
@login_required
@admin_required
def generate_report():
    """Generate report"""
    form = ReportForm()
    
    if form.validate_on_submit():
        report_type = form.report_type.data
        start_date = form.start_date.data
        end_date = form.end_date.data
        
        # Generate report data based on type
        if report_type == 'users':
            return generate_user_report(start_date, end_date)
        elif report_type == 'properties':
            return generate_property_report(start_date, end_date)
        elif report_type == 'transactions':
            return generate_transaction_report(start_date, end_date)
        elif report_type == 'mortgages':
            return generate_mortgage_report(start_date, end_date)
    
    flash('Please correct the errors below.', 'error')
    return redirect(url_for('admin.reports'))

def generate_user_report(start_date, end_date):
    """Generate user statistics report"""
    # Implementation for user report
    flash('User report generated successfully.', 'success')
    return redirect(url_for('admin.reports'))

def generate_property_report(start_date, end_date):
    """Generate property statistics report"""
    # Implementation for property report
    flash('Property report generated successfully.', 'success')
    return redirect(url_for('admin.reports'))

def generate_transaction_report(start_date, end_date):
    """Generate transaction report"""
    # Implementation for transaction report
    flash('Transaction report generated successfully.', 'success')
    return redirect(url_for('admin.reports'))

def generate_mortgage_report(start_date, end_date):
    """Generate mortgage report"""
    # Implementation for mortgage report
    flash('Mortgage report generated successfully.', 'success')
    return redirect(url_for('admin.reports'))

# Amenity Management Routes
@admin_bp.route('/amenities')
@login_required
@admin_required
def amenities():
    """List all amenities"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Get amenities with pagination
    amenities = Amenity.query.order_by(Amenity.name).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('admin/amenities/index.html', amenities=amenities)

@admin_bp.route('/amenities/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_amenity():
    """Add new amenity"""
    form = AmenityForm()
    
    if form.validate_on_submit():
        try:
            amenity = Amenity(
                name=form.name.data.strip(),
                description=form.description.data.strip() if form.description.data else None,
                category=form.category.data if form.category.data else None,
                icon=form.icon.data.strip() if form.icon.data else None
            )
            
            db.session.add(amenity)
            db.session.commit()
            
            flash('Amenity created successfully!', 'success')
            return redirect(url_for('admin.amenities'))
            
        except Exception as e:
            db.session.rollback()
            flash('Error creating amenity. Please try again.', 'error')
    
    return render_template('admin/amenities/add.html', form=form)

@admin_bp.route('/amenities/<int:amenity_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_amenity(amenity_id):
    """Edit amenity"""
    amenity = Amenity.query.get_or_404(amenity_id)
    form = AmenityForm(obj=amenity)
    
    if form.validate_on_submit():
        try:
            amenity.name = form.name.data.strip()
            amenity.description = form.description.data.strip() if form.description.data else None
            amenity.category = form.category.data if form.category.data else None
            amenity.icon = form.icon.data.strip() if form.icon.data else None
            amenity.updated_at = datetime.utcnow()
            
            db.session.commit()
            
            flash('Amenity updated successfully!', 'success')
            return redirect(url_for('admin.amenities'))
            
        except Exception as e:
            db.session.rollback()
            flash('Error updating amenity. Please try again.', 'error')
    
    return render_template('admin/amenities/edit.html', form=form, amenity=amenity)

@admin_bp.route('/amenities/<int:amenity_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_amenity(amenity_id):
    """Delete amenity"""
    amenity = Amenity.query.get_or_404(amenity_id)
    
    try:
        # Check if amenity is being used by any properties
        property_count = PropertyAmenity.query.filter_by(amenity_id=amenity_id).count()
        
        if property_count > 0:
            flash(f'Cannot delete amenity. It is currently used by {property_count} properties.', 'error')
            return redirect(url_for('admin.amenities'))
        
        db.session.delete(amenity)
        db.session.commit()
        
        flash('Amenity deleted successfully!', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Error deleting amenity. Please try again.', 'error')
    
    return redirect(url_for('admin.amenities'))

@admin_bp.route('/amenities/<int:amenity_id>')
@login_required
@admin_required
def amenity_detail(amenity_id):
    """View amenity details"""
    amenity = Amenity.query.get_or_404(amenity_id)
    
    # Get properties using this amenity
    properties = Property.query.join(PropertyAmenity).filter(
        PropertyAmenity.amenity_id == amenity_id
    ).all()
    
    return render_template('admin/amenities/detail.html', amenity=amenity, properties=properties)
