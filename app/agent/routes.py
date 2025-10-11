from flask import render_template, redirect, url_for, flash, request, jsonify, current_app, session
from flask_login import login_required, current_user
from functools import wraps
from sqlalchemy import or_, and_, func, desc
from datetime import datetime, date, timedelta
import os
import json
from werkzeug.utils import secure_filename

from app import db
from app.models import (User, Agent, Property, Category, Type, Transaction, Mortgage, 
                       PropertyPrice, PropertyImage, PropertyAmenity, AgentBalance,
                       PropertyFeatures, MLPricePrediction, WithdrawalRequest, Amenity)
from app.forms import (PropertyForm, PropertyFeaturesForm, PropertyPriceForm, 
                      PropertyImageForm, AmenityForm, PropertySearchForm, WithdrawalRequestForm,
                      PropertyStep1Form, PropertyStep2Form, PropertyStep3Form, PropertyStep4Form)
from .ml_service import price_predictor
from . import agent_bp

def agent_required(f):
    """Decorator to require agent privileges"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_agent():
            flash('Access denied. Agent privileges required.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

# Property Management Routes
@agent_bp.route('/properties')
@login_required
@agent_required
def properties():
    """Agent's property management page"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Get search parameters
    search = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    category_filter = request.args.get('category', '')
    
    # Build query for agent's properties only
    query = Property.query.filter_by(agent_id=current_user.agent.id)
    
    if search:
        query = query.filter(
            or_(
                Property.name.contains(search),
                Property.address.contains(search),
                Property.description.contains(search)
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
    
    return render_template('agent/properties/index.html', 
                         properties=properties, form=form, categories=categories)

@agent_bp.route('/properties/add', methods=['GET', 'POST'])
@login_required
@agent_required
def add_property():
    """Add new property - Step 1: Basic Information"""
    form = PropertyStep1Form()
    
    # Populate category and type choices
    form.category.choices = [(c.id, c.name) for c in Category.query.order_by(Category.name).all()]
    form.type.choices = [(t.id, t.name) for t in Type.query.order_by(Type.name).all()]
    
    if form.validate_on_submit() and form.next_step.data:
        # Store form data in session for multi-step process
        session['property_data'] = {
            'title': form.title.data,
            'location': form.location.data,
            'description': form.description.data,
            'bedrooms': form.bedrooms.data,
            'bathrooms': form.bathrooms.data,
            'area': float(form.area.data),
            'category_id': form.category.data,
            'type_id': form.type.data
        }
        return redirect(url_for('agent.add_property_step2'))
    
    return render_template('agent/properties/add_step1.html', form=form)

@agent_bp.route('/properties/<int:property_id>/features', methods=['GET', 'POST'])
@login_required
@agent_required
def property_features(property_id):
    """Add/edit property features for ML pricing"""
    property = Property.query.filter_by(id=property_id, agent_id=current_user.agent.id).first_or_404()
    
    # Get or create property features
    features = PropertyFeatures.query.filter_by(property_id=property_id).first()
    if not features:
        features = PropertyFeatures(property_id=property_id)
        db.session.add(features)
        db.session.commit()
    
    form = PropertyFeaturesForm(obj=features)
    
    if form.validate_on_submit():
        try:
            # Update features
            features.age = form.age.data
            features.condition_score = form.condition_score.data
            features.renovation_year = form.renovation_year.data
            features.proximity_schools = form.proximity_schools.data
            features.proximity_hospitals = form.proximity_hospitals.data
            features.proximity_transport = form.proximity_transport.data
            features.neighborhood_rating = form.neighborhood_rating.data
            
            db.session.commit()
            
            flash('Property features saved successfully!', 'success')
            return redirect(url_for('agent.property_pricing', property_id=property_id))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while saving features. Please try again.', 'error')
    
    return render_template('agent/properties/features.html', property=property, form=form)

@agent_bp.route('/properties/<int:property_id>/pricing', methods=['GET', 'POST'])
@login_required
@agent_required
def property_pricing(property_id):
    """Set property price with ML prediction"""
    property = Property.query.filter_by(id=property_id, agent_id=current_user.agent.id).first_or_404()
    features = PropertyFeatures.query.filter_by(property_id=property_id).first()
    
    form = PropertyPriceForm()
    ml_prediction = None
    
    # Check for existing ML prediction in database first
    from app.models import MLPricePrediction
    existing_prediction = MLPricePrediction.query.filter_by(property_id=property_id).order_by(MLPricePrediction.prediction_date.desc()).first()
    
    if existing_prediction:
        # Use existing prediction from database
        ml_prediction = existing_prediction
        
        # Pre-fill form with existing prediction if no price set yet
        if not property.prices.first():
            form.amount.data = existing_prediction.predicted_price
    elif features:
        # Generate new prediction if features are available but no existing prediction
        property_data = {
            'area': float(property.area),
            'bathrooms': int(property.bathrooms),
            'age': features.age or 10,
            'condition_score': features.condition_score or 7,
            'renovation_year': features.renovation_year or 0,
            'proximity_schools': features.proximity_schools or 2.0,
            'proximity_hospitals': features.proximity_hospitals or 3.0,
            'proximity_transport': features.proximity_transport or 1.5,
            'neighborhood_rating': features.neighborhood_rating or 7
        }
        
        prediction_dict = price_predictor.predict_price(property_data)
        
        # Store prediction in database
        price_predictor.store_prediction(property_id, prediction_dict)
        
        # Get the stored prediction object
        ml_prediction = MLPricePrediction.query.filter_by(property_id=property_id).order_by(MLPricePrediction.prediction_date.desc()).first()
        
        # Pre-fill form with ML prediction if no price set yet
        if not property.prices.first() and ml_prediction:
            form.amount.data = ml_prediction.predicted_price
    
    if form.validate_on_submit():
        try:
            # Create new price entry
            price = PropertyPrice(
                property_id=property_id,
                amount=form.amount.data
            )
            db.session.add(price)
            db.session.commit()
            
            flash('Property price set successfully!', 'success')
            return redirect(url_for('agent.property_detail', property_id=property_id))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while setting the price. Please try again.', 'error')
    
    return render_template('agent/properties/pricing.html', 
                         property=property, form=form, ml_prediction=ml_prediction)

@agent_bp.route('/properties/<int:property_id>/generate-ai-price', methods=['POST'])
@login_required
@agent_required
def generate_ai_price(property_id):
    """Generate AI price prediction with processing animation"""
    import time
    from app.agent.ml_service import PropertyPricePredictor
    
    property = Property.query.filter_by(id=property_id, agent_id=current_user.agent.id).first_or_404()
    features = PropertyFeatures.query.filter_by(property_id=property_id).first()
    
    if not features:
        return jsonify({
            'success': False,
            'error': 'Property features not found. Please add property features first.'
        })
    
    try:
        # Simulate processing time for better UX
        time.sleep(2)
        
        # Prepare property data for ML prediction
        property_data = {
            'area': float(property.area),
            'bathrooms': int(property.bathrooms),
            'bedrooms': int(property.bedrooms),
            'age': features.age or 10,
            'condition_score': features.condition_score or 7,
            'renovation_year': features.renovation_year or 0,
            'proximity_schools': features.proximity_schools or 2.0,
            'proximity_hospitals': features.proximity_hospitals or 3.0,
            'proximity_transport': features.proximity_transport or 1.5,
            'neighborhood_rating': features.neighborhood_rating or 7
        }
        
        # Generate AI prediction
        price_predictor = PropertyPricePredictor()
        ml_prediction = price_predictor.predict_price(property_data)
        
        # Store prediction in database
        price_predictor.store_prediction(property_id, ml_prediction)
        
        # Format response with Zimbabwean market context
        response = {
            'success': True,
            'prediction': {
                'predicted_price': round(ml_prediction['predicted_price'], 2),
                'confidence_score': round(ml_prediction['confidence_score'] * 100, 1),
                'model_version': ml_prediction['model_version'],
                'price_range': {
                    'min': round(ml_prediction['predicted_price'] * 0.85, 2),
                    'max': round(ml_prediction['predicted_price'] * 1.15, 2)
                },
                'market_context': {
                    'currency': 'USD',
                    'market': 'Zimbabwe',
                    'price_per_sqm': round(ml_prediction['predicted_price'] / float(property.area), 2)
                }
            }
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error generating AI price: {str(e)}'
        })

@agent_bp.route('/properties/<int:property_id>')
@login_required
@agent_required
def property_detail(property_id):
    """Property detail page"""
    property = Property.query.filter_by(id=property_id, agent_id=current_user.agent.id).first_or_404()
    
    # Get property details
    current_price = property.get_current_price()
    images = property.images.all()
    amenities = property.property_amenities.all()
    features = property.features
    transactions = property.transactions.order_by(desc(Transaction.created_at)).limit(5).all()
    ml_predictions = MLPricePrediction.query.filter_by(property_id=property_id).order_by(desc(MLPricePrediction.prediction_date)).limit(3).all()
    
    return render_template('agent/properties/detail.html', 
                         property=property, current_price=current_price,
                         images=images, amenities=amenities, features=features,
                         transactions=transactions, ml_predictions=ml_predictions)

@agent_bp.route('/properties/<int:property_id>/edit', methods=['GET', 'POST'])
@login_required
@agent_required
def edit_property(property_id):
    """Edit property"""
    property = Property.query.filter_by(id=property_id, agent_id=current_user.agent.id).first_or_404()
    form = PropertyForm(obj=property)
    
    # Populate category and type choices
    form.category.choices = [(c.id, c.name) for c in Category.query.order_by(Category.name).all()]
    form.type.choices = [(t.id, t.name) for t in Type.query.order_by(Type.name).all()]
    
    if form.validate_on_submit():
        try:
            # Update property fields
            property.title = form.title.data.strip()
            property.name = form.title.data.strip()  # Keep name in sync with title
            property.location = form.location.data.strip()
            property.address = form.location.data.strip()  # Keep address in sync with location
            property.description = form.description.data.strip()
            property.bedrooms = form.bedrooms.data
            property.bathrooms = form.bathrooms.data
            property.area = form.area.data
            property.category_id = form.category.data
            property.type_id = form.type.data
            
            # Handle new image uploads
            if form.images.data:
                import os
                from werkzeug.utils import secure_filename
                import uuid
                
                # Create uploads directory if it doesn't exist
                upload_dir = os.path.join(current_app.static_folder, 'uploads')
                os.makedirs(upload_dir, exist_ok=True)
                
                for file in form.images.data:
                    if file and file.filename:
                        filename = secure_filename(file.filename)
                        # Generate unique filename
                        unique_filename = f"{uuid.uuid4()}_{filename}"
                        file_path = os.path.join(upload_dir, unique_filename)
                        
                        # Save the file
                        file.save(file_path)
                        
                        # Create PropertyImage record
                        property_image = PropertyImage(
                            property_id=property.id,
                            file_path=unique_filename
                        )
                        db.session.add(property_image)
            
            db.session.commit()
            flash('Property updated successfully.', 'success')
            return redirect(url_for('agent.property_detail', property_id=property_id))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while updating the property.', 'error')
    
    # Get existing images for display
    existing_images = property.images.all()
    
    return render_template('agent/properties/edit.html', property=property, form=form, existing_images=existing_images)

@agent_bp.route('/properties/<int:property_id>/images/<int:image_id>/delete', methods=['POST'])
@login_required
@agent_required
def delete_property_image(property_id, image_id):
    """Delete a property image"""
    property = Property.query.filter_by(id=property_id, agent_id=current_user.agent.id).first_or_404()
    image = PropertyImage.query.filter_by(id=image_id, property_id=property_id).first_or_404()
    
    try:
        # Delete the file from disk
        import os
        file_path = os.path.join(current_app.static_folder, 'uploads', image.file_path)
        if os.path.exists(file_path):
            os.remove(file_path)
        
        # Delete the database record
        db.session.delete(image)
        db.session.commit()
        
        flash('Image deleted successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while deleting the image.', 'error')
    
    return redirect(url_for('agent.edit_property', property_id=property_id))

@agent_bp.route('/properties/<int:property_id>/images', methods=['GET', 'POST'])
@login_required
@agent_required
def property_images(property_id):
    """Manage property images"""
    property = Property.query.filter_by(id=property_id, agent_id=current_user.agent.id).first_or_404()
    images = property.images.all()
    
    form = PropertyImageForm()
    
    if form.validate_on_submit():
        try:
            uploaded_files = form.images.data
            if uploaded_files and uploaded_files[0].filename:
                import os
                from werkzeug.utils import secure_filename
                import uuid
                
                # Create uploads directory if it doesn't exist
                upload_dir = os.path.join(current_app.static_folder, 'uploads')
                os.makedirs(upload_dir, exist_ok=True)
                
                for file in uploaded_files:
                    if file and file.filename:
                        filename = secure_filename(file.filename)
                        # Create unique filename
                        unique_filename = f"{uuid.uuid4()}_{filename}"
                        file_path = os.path.join(upload_dir, unique_filename)
                        
                        # Save the file
                        file.save(file_path)
                        
                        # Create PropertyImage record
                        property_image = PropertyImage(
                            property_id=property.id,
                            file_path=unique_filename
                        )
                        db.session.add(property_image)
                
                db.session.commit()
                flash('Images uploaded successfully.', 'success')
                return redirect(url_for('agent.property_images', property_id=property_id))
            else:
                flash('Please select at least one image to upload.', 'error')
            
        except Exception as e:
            db.session.rollback()
            flash(f'An error occurred while uploading images: {str(e)}', 'error')
    else:
        # Form validation failed
        if form.images.errors:
            flash(f'Image upload error: {form.images.errors[0]}', 'error')
    
    return render_template('agent/properties/images.html', property=property, form=form, images=images)

@agent_bp.route('/properties/<int:property_id>/amenities', methods=['GET', 'POST'])
@login_required
@agent_required
def property_amenities(property_id):
    """Manage property amenities"""
    property = Property.query.filter_by(id=property_id, agent_id=current_user.agent.id).first_or_404()
    amenities = property.property_amenities.all()
    
    form = AmenityForm()
    
    if form.validate_on_submit():
        try:
            amenity = PropertyAmenity(
                property_id=property_id,
                name=form.name.data.strip()
            )
            db.session.add(amenity)
            db.session.commit()
            flash('Amenity added successfully!', 'success')
            return redirect(url_for('agent.property_amenities', property_id=property_id))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while adding the amenity.', 'error')
    
    return render_template('agent/properties/amenities.html', property=property, amenities=amenities, form=form)

@agent_bp.route('/properties/<int:property_id>/delete-amenity/<int:amenity_id>', methods=['POST'])
@login_required
@agent_required
def delete_amenity(property_id, amenity_id):
    """Delete property amenity"""
    property = Property.query.filter_by(id=property_id, agent_id=current_user.agent.id).first_or_404()
    amenity = PropertyAmenity.query.filter_by(id=amenity_id, property_id=property_id).first_or_404()
    
    try:
        db.session.delete(amenity)
        db.session.commit()
        flash('Amenity deleted successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while deleting the amenity.', 'error')
    
    return redirect(url_for('agent.property_amenities', property_id=property_id))

@agent_bp.route('/properties/<int:property_id>/delete', methods=['POST'])
@login_required
@agent_required
def delete_property(property_id):
    """Delete property"""
    property = Property.query.filter_by(id=property_id, agent_id=current_user.agent.id).first_or_404()
    
    # Check if property has transactions
    if property.transactions.count() > 0:
        flash('Cannot delete property that has transactions.', 'error')
        return redirect(url_for('agent.properties'))
    
    try:
        property_name = property.name
        db.session.delete(property)
        db.session.commit()
        flash(f'Property "{property_name}" has been deleted.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while deleting the property.', 'error')
    
    return redirect(url_for('agent.properties'))

# Transaction Management Routes
@agent_bp.route('/transactions')
@login_required
@agent_required
def transactions():
    """Agent's transaction management page"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Get transactions for agent's properties
    query = Transaction.query.join(Property, Transaction.property_id == Property.id).filter(Property.agent_id == current_user.agent.id)
    
    # Paginate results
    transactions = query.order_by(desc(Transaction.created_at)).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('agent/transactions/index.html', transactions=transactions)

@agent_bp.route('/transactions/<int:transaction_id>')
@login_required
@agent_required
def transaction_detail(transaction_id):
    """Transaction detail page"""
    transaction = Transaction.query.join(Property, Transaction.property_id == Property.id).filter(
        Transaction.id == transaction_id,
        Property.agent_id == current_user.agent.id
    ).first_or_404()
    
    return render_template('agent/transactions/detail.html', transaction=transaction)

# Balance and Earnings Routes
@agent_bp.route('/balance')
@login_required
@agent_required
def balance():
    """Agent balance and earnings page"""
    agent = current_user.agent
    balance = agent.balance
    
    # Get recent transactions for earnings calculation
    recent_transactions = Transaction.query.join(Property, Transaction.property_id == Property.id).filter(
        Property.agent_id == agent.id,
        Transaction.status == 'completed'
    ).order_by(desc(Transaction.created_at)).limit(10).all()
    
    # Get withdrawal requests
    withdrawal_requests = WithdrawalRequest.query.filter_by(agent_id=agent.id).order_by(desc(WithdrawalRequest.created_at)).limit(5).all()
    
    # Calculate total earnings (all money from sold properties goes to agent)
    total_earnings = db.session.query(func.sum(Transaction.amount)).join(Property, Transaction.property_id == Property.id).filter(
        Property.agent_id == agent.id,
        Transaction.status == 'completed'
    ).scalar() or 0
    
    return render_template('agent/balance/index.html', 
                         balance=balance, recent_transactions=recent_transactions,
                         withdrawal_requests=withdrawal_requests, total_earnings=total_earnings)

@agent_bp.route('/balance/withdraw', methods=['GET', 'POST'])
@login_required
@agent_required
def request_withdrawal():
    """Request balance withdrawal"""
    agent = current_user.agent
    balance = db.session.query(func.sum(Transaction.amount)).join(Property, Transaction.property_id == Property.id).filter(
                    Property.agent_id == agent.id,
                    Transaction.status == 'completed'
                ).scalar() or 0
    
    form = WithdrawalRequestForm()
    
    if form.validate_on_submit():
        try:
            if form.amount.data > balance:
                flash('Insufficient balance for this withdrawal.', 'error')
                return render_template('agent/balance/withdraw.html', form=form, balance=balance)
            
            withdrawal_request = WithdrawalRequest(
                agent_id=agent.id,
                amount=form.amount.data,
                request_reason=form.request_reason.data
            )
            db.session.add(withdrawal_request)
            db.session.commit()
            
            flash('Withdrawal request submitted successfully. It will be reviewed by admin.', 'success')
            return redirect(url_for('agent.balance'))
            
        except Exception as e:
            db.session.rollback()
            print(e)
            flash('An error occurred while submitting the withdrawal request.', 'error')
    
    return render_template('agent/balance/withdraw.html', form=form, balance=balance)

# ML Insights Routes
@agent_bp.route('/ml-insights')
@login_required
@agent_required
def ml_insights():
    """ML insights and model performance"""
    agent = current_user.agent
    
    # Get ML predictions for agent's properties
    ml_predictions = MLPricePrediction.query.join(Property, MLPricePrediction.property_id == Property.id).filter(
        Property.agent_id == agent.id
    ).order_by(desc(MLPricePrediction.prediction_date)).limit(20).all()
    
    # Get feature importance
    feature_importance = price_predictor.get_feature_importance()
    
    # Calculate prediction accuracy
    predictions_with_actual = [p for p in ml_predictions if p.actual_sale_price]
    accuracy_stats = {}
    if predictions_with_actual:
        errors = [abs(p.predicted_price - p.actual_sale_price) / p.actual_sale_price 
                 for p in predictions_with_actual]
        accuracy_stats = {
            'total_predictions': len(predictions_with_actual),
            'average_error': sum(errors) / len(errors) * 100,
            'accuracy': max(0, 100 - (sum(errors) / len(errors) * 100))
        }
    
    return render_template('agent/ml_insights/index.html', 
                         ml_predictions=ml_predictions, feature_importance=feature_importance,
                         accuracy_stats=accuracy_stats)

# API Routes for AJAX
@agent_bp.route('/api/predict-price', methods=['POST'])
@login_required
@agent_required
def api_predict_price():
    """API endpoint for ML price prediction"""
    try:
        data = request.get_json()
        prediction = price_predictor.predict_price(data)
        return jsonify({
            'success': True,
            'prediction': prediction
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@agent_bp.route('/api/delete-image/<int:image_id>', methods=['POST'])
@login_required
@agent_required
def api_delete_image(image_id):
    """API endpoint to delete property image"""
    try:
        image = PropertyImage.query.get_or_404(image_id)
        property = Property.query.filter_by(id=image.property_id, agent_id=current_user.agent.id).first_or_404()
        
        # Delete file
        file_path = os.path.join(current_app.static_folder, image.file_path)
        if os.path.exists(file_path):
            os.remove(file_path)
        
        # Delete from database
        db.session.delete(image)
        db.session.commit()
        
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Multi-step Property Creation Routes
@agent_bp.route('/properties/add/step2', methods=['GET', 'POST'])
@login_required
@agent_required
def add_property_step2():
    """Add new property - Step 2: Features"""
    if 'property_data' not in session:
        flash('Please start from the beginning.', 'error')
        return redirect(url_for('agent.add_property'))
    
    form = PropertyStep2Form()
    
    if form.validate_on_submit():
        if form.previous_step.data:
            return redirect(url_for('agent.add_property'))
        elif form.next_step.data:
            # Store features data in session
            session['property_features'] = {
                'age': form.age.data,
                'condition_score': form.condition_score.data,
                'renovation_year': form.renovation_year.data,
                'proximity_schools': float(form.proximity_schools.data) if form.proximity_schools.data else None,
                'proximity_hospitals': float(form.proximity_hospitals.data) if form.proximity_hospitals.data else None,
                'proximity_transport': float(form.proximity_transport.data) if form.proximity_transport.data else None,
                'neighborhood_rating': form.neighborhood_rating.data
            }
            return redirect(url_for('agent.add_property_step3'))
    
    return render_template('agent/properties/add_step2.html', form=form)

@agent_bp.route('/properties/add/step3', methods=['GET', 'POST'])
@login_required
@agent_required
def add_property_step3():
    """Add new property - Step 3: Images and Amenities"""
    if 'property_data' not in session or 'property_features' not in session:
        flash('Please start from the beginning.', 'error')
        return redirect(url_for('agent.add_property'))
    
    form = PropertyStep3Form()
    
    # Populate amenities choices
    form.amenities.choices = [(a.id, a.name) for a in Amenity.query.all()]
    
    if form.validate_on_submit():
        if form.previous_step.data:
            return redirect(url_for('agent.add_property_step2'))
        elif form.next_step.data:
            # Store images and amenities data in session
            session['property_images'] = []
            session['property_amenities'] = form.amenities.data
            session['custom_amenity'] = form.custom_amenity.data
            
            # Handle file uploads
            if form.images.data:
                import os
                from werkzeug.utils import secure_filename
                
                # Create uploads directory if it doesn't exist
                upload_dir = os.path.join(current_app.static_folder, 'uploads')
                os.makedirs(upload_dir, exist_ok=True)
                
                for file in form.images.data:
                    if file and file.filename:
                        filename = secure_filename(file.filename)
                        # Generate unique filename
                        import uuid
                        unique_filename = f"{uuid.uuid4()}_{filename}"
                        file_path = os.path.join(upload_dir, unique_filename)
                        
                        # Save the file
                        file.save(file_path)
                        
                        # Store file info for later processing
                        session['property_images'].append({
                            'filename': unique_filename,
                            'original_filename': filename,
                            'content_type': file.content_type
                        })
            
            return redirect(url_for('agent.add_property_step4'))
    
    return render_template('agent/properties/add_step3.html', form=form)

@agent_bp.route('/properties/add/step4', methods=['GET', 'POST'])
@login_required
@agent_required
def add_property_step4():
    """Add new property - Step 4: ML Price and Final Price"""
    if 'property_data' not in session or 'property_features' not in session:
        flash('Please start from the beginning.', 'error')
        return redirect(url_for('agent.add_property'))
    
    form = PropertyStep4Form()
    
    # Get ML prediction
    property_data = session['property_data']
    features_data = session['property_features']
    
    # Prepare features for ML prediction
    ml_features = {
        'bedrooms': property_data['bedrooms'],
        'bathrooms': property_data['bathrooms'],
        'area': property_data['area'],
        'age': features_data.get('age', 0),
        'condition_score': features_data['condition_score'],
        'neighborhood_rating': features_data['neighborhood_rating'],
        'proximity_schools': features_data.get('proximity_schools', 0),
        'proximity_hospitals': features_data.get('proximity_hospitals', 0),
        'proximity_transport': features_data.get('proximity_transport', 0)
    }
    
    # Get ML prediction
    try:
        predicted_price, confidence = price_predictor.predict_price(ml_features)
        form.ml_suggested_price.data = predicted_price
        form.ml_confidence.data = confidence
    except Exception as e:
        predicted_price = None
        confidence = 0
        flash('Could not generate ML price prediction. Please set price manually.', 'warning')
    
    if form.validate_on_submit():
        if form.previous_step.data:
            return redirect(url_for('agent.add_property_step3'))
        elif form.submit.data:
            # Create the property
            property = Property(
                title=property_data['title'],
                name=property_data['title'],  # Set name same as title for backward compatibility
                location=property_data['location'],
                address=property_data['location'],  # Set address same as location for backward compatibility
                description=property_data['description'],
                bedrooms=property_data['bedrooms'],
                bathrooms=property_data['bathrooms'],
                area=property_data['area'],
                category_id=property_data['category_id'],
                type_id=property_data['type_id'],
                agent_id=current_user.agent.id,
                status='available'
            )
            
            db.session.add(property)
            db.session.flush()  # Get the property ID
            
            # Create property features
            features = PropertyFeatures(
                property_id=property.id,
                age=features_data.get('age'),
                condition_score=features_data['condition_score'],
                renovation_year=features_data.get('renovation_year'),
                proximity_schools=features_data.get('proximity_schools'),
                proximity_hospitals=features_data.get('proximity_hospitals'),
                proximity_transport=features_data.get('proximity_transport'),
                neighborhood_rating=features_data['neighborhood_rating']
            )
            db.session.add(features)
            
            # Create property price
            final_price = float(form.final_price.data)
            price = PropertyPrice(
                property_id=property.id,
                amount=final_price
            )
            db.session.add(price)
            
            # Store ML prediction if available
            if predicted_price:
                ml_prediction = MLPricePrediction(
                    property_id=property.id,
                    predicted_price=predicted_price,
                    confidence_score=confidence,
                    model_version='1.0',
                    features_used=str(ml_features)
                )
                db.session.add(ml_prediction)
            
            # Add amenities
            amenities_data = session.get('property_amenities', [])
            for amenity_id in amenities_data:
                property_amenity = PropertyAmenity(
                    property_id=property.id,
                    amenity_id=amenity_id
                )
                db.session.add(property_amenity)
            
            # Add custom amenity if provided
            custom_amenity_name = session.get('custom_amenity')
            if custom_amenity_name:
                custom_amenity = Amenity(name=custom_amenity_name)
                db.session.add(custom_amenity)
                db.session.flush()
                
                property_amenity = PropertyAmenity(
                    property_id=property.id,
                    amenity_id=custom_amenity.id
                )
                db.session.add(property_amenity)
            
            # Handle image uploads
            images_data = session.get('property_images', [])
            if images_data:
                for img_data in images_data:
                    # Create PropertyImage record with the saved file
                    property_image = PropertyImage(
                        property_id=property.id,
                        file_path=img_data['filename']
                    )
                    db.session.add(property_image)
            
            db.session.commit()
            
            # Clear session data
            session.pop('property_data', None)
            session.pop('property_features', None)
            session.pop('property_images', None)
            session.pop('property_amenities', None)
            session.pop('custom_amenity', None)
            
            flash('Property created successfully!', 'success')
            return redirect(url_for('agent.properties'))
    
    return render_template('agent/properties/add_step4.html', form=form, 
                         predicted_price=predicted_price, confidence=confidence)
