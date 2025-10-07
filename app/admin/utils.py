"""
Admin utility functions for the Property Platform
"""

from flask import current_app
from app import db
from app.models import User, Property, Transaction, Mortgage, Category, Type
from sqlalchemy import func, desc
from datetime import datetime, timedelta

def get_platform_statistics():
    """Get comprehensive platform statistics for admin dashboard"""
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
        'pending_transactions': Transaction.query.filter_by(status='pending').count(),
        'failed_transactions': Transaction.query.filter_by(status='failed').count(),
        'total_mortgages': Mortgage.query.count(),
        'approved_mortgages': Mortgage.query.filter_by(status='approved').count(),
        'pending_mortgages': Mortgage.query.filter_by(status='pending').count(),
        'rejected_mortgages': Mortgage.query.filter_by(status='rejected').count(),
        'total_categories': Category.query.count(),
        'total_types': Type.query.count(),
    }
    
    # Calculate revenue from completed transactions
    revenue_result = db.session.query(func.sum(Transaction.amount)).filter_by(status='completed').scalar()
    stats['total_revenue'] = float(revenue_result) if revenue_result else 0.0
    
    return stats

def get_recent_activity(limit=10):
    """Get recent platform activity"""
    activity = {
        'recent_users': User.query.order_by(desc(User.created_at)).limit(limit).all(),
        'recent_properties': Property.query.order_by(desc(Property.created_at)).limit(limit).all(),
        'recent_transactions': Transaction.query.order_by(desc(Transaction.created_at)).limit(limit).all(),
        'recent_mortgages': Mortgage.query.order_by(desc(Mortgage.created_at)).limit(limit).all(),
    }
    return activity

def get_user_growth_data(days=30):
    """Get user growth data for the last N days"""
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    # Get daily user registrations
    daily_registrations = db.session.query(
        func.date(User.created_at).label('date'),
        func.count(User.id).label('count')
    ).filter(
        User.created_at >= start_date,
        User.created_at <= end_date
    ).group_by(func.date(User.created_at)).all()
    
    return daily_registrations

def get_transaction_analytics(days=30):
    """Get transaction analytics for the last N days"""
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    # Get transaction volume by status
    status_analytics = db.session.query(
        Transaction.status,
        func.count(Transaction.id).label('count'),
        func.sum(Transaction.amount).label('total_amount')
    ).filter(
        Transaction.created_at >= start_date,
        Transaction.created_at <= end_date
    ).group_by(Transaction.status).all()
    
    # Get transaction volume by payment method
    method_analytics = db.session.query(
        Transaction.method,
        func.count(Transaction.id).label('count'),
        func.sum(Transaction.amount).label('total_amount')
    ).filter(
        Transaction.created_at >= start_date,
        Transaction.created_at <= end_date
    ).group_by(Transaction.method).all()
    
    return {
        'by_status': status_analytics,
        'by_method': method_analytics
    }

def get_property_analytics():
    """Get property analytics"""
    # Get properties by category
    category_analytics = db.session.query(
        Category.name,
        func.count(Property.id).label('count')
    ).join(Property).group_by(Category.name).all()
    
    # Get properties by type
    type_analytics = db.session.query(
        Type.name,
        func.count(Property.id).label('count')
    ).join(Property).group_by(Type.name).all()
    
    # Get average property price by category
    price_analytics = db.session.query(
        Category.name,
        func.avg(PropertyPrice.amount).label('avg_price')
    ).join(Property).join(PropertyPrice).group_by(Category.name).all()
    
    return {
        'by_category': category_analytics,
        'by_type': type_analytics,
        'avg_prices': price_analytics
    }

def search_users(query, role=None, verified=None, limit=50):
    """Search users with filters"""
    search_query = User.query
    
    if query:
        search_query = search_query.filter(
            User.name.contains(query) | User.email.contains(query)
        )
    
    if role:
        search_query = search_query.filter(User.role == role)
    
    if verified is not None:
        search_query = search_query.filter(User.verified == verified)
    
    return search_query.order_by(desc(User.created_at)).limit(limit).all()

def search_properties(query, status=None, category_id=None, limit=50):
    """Search properties with filters"""
    search_query = Property.query.join(Agent, Property.agent_id == Agent.id).join(User, Agent.user_id == User.id)
    
    if query:
        search_query = search_query.filter(
            Property.name.contains(query) | 
            Property.address.contains(query) |
            User.name.contains(query)
        )
    
    if status:
        search_query = search_query.filter(Property.status == status)
    
    if category_id:
        search_query = search_query.filter(Property.category_id == category_id)
    
    return search_query.order_by(desc(Property.created_at)).limit(limit).all()

def search_transactions(query, status=None, method=None, limit=50):
    """Search transactions with filters"""
    search_query = Transaction.query.join(User, Transaction.user_id == User.id).join(Property, Transaction.property_id == Property.id)
    
    if query:
        search_query = search_query.filter(
            User.name.contains(query) |
            Property.name.contains(query) |
            Transaction.amount.contains(query)
        )
    
    if status:
        search_query = search_query.filter(Transaction.status == status)
    
    if method:
        search_query = search_query.filter(Transaction.method == method)
    
    return search_query.order_by(desc(Transaction.created_at)).limit(limit).all()

def search_mortgages(query, status=None, limit=50):
    """Search mortgages with filters"""
    search_query = Mortgage.query.join(User, Mortgage.user_id == User.id).join(Property, Mortgage.property_id == Property.id).join(Bank, Mortgage.bank_id == Bank.id)
    
    if query:
        search_query = search_query.filter(
            User.name.contains(query) |
            Property.name.contains(query) |
            Bank.name.contains(query)
        )
    
    if status:
        search_query = search_query.filter(Mortgage.status == status)
    
    return search_query.order_by(desc(Mortgage.created_at)).limit(limit).all()

def export_user_data(user_ids=None):
    """Export user data for reporting"""
    query = User.query
    
    if user_ids:
        query = query.filter(User.id.in_(user_ids))
    
    users = query.all()
    
    export_data = []
    for user in users:
        user_data = {
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'role': user.role,
            'verified': user.verified,
            'created_at': user.created_at.isoformat(),
            'updated_at': user.updated_at.isoformat()
        }
        
        # Add role-specific data
        if user.is_agent() and user.agent:
            user_data.update({
                'business_name': user.agent.fullname,
                'phone': user.agent.phone,
                'address': user.agent.address
            })
        elif user.is_bank() and user.bank:
            user_data.update({
                'bank_name': user.bank.name,
                'phone': user.bank.phone,
                'address': user.bank.address
            })
        elif user.is_customer() and user.customer_personal:
            user_data.update({
                'firstnames': user.customer_personal.firstnames,
                'surname': user.customer_personal.surname,
                'national_id': user.customer_personal.nationalid,
                'gender': user.customer_personal.gender,
                'marital_status': user.customer_personal.marital_status,
                'phone': user.customer_personal.phone,
                'address': user.customer_personal.address
            })
        
        export_data.append(user_data)
    
    return export_data

def generate_platform_report(start_date=None, end_date=None):
    """Generate comprehensive platform report"""
    if not start_date:
        start_date = datetime.utcnow() - timedelta(days=30)
    if not end_date:
        end_date = datetime.utcnow()
    
    report = {
        'period': {
            'start_date': start_date.isoformat(),
            'end_date': end_date.isoformat()
        },
        'statistics': get_platform_statistics(),
        'user_growth': get_user_growth_data(),
        'transaction_analytics': get_transaction_analytics(),
        'property_analytics': get_property_analytics(),
        'recent_activity': get_recent_activity()
    }
    
    return report
