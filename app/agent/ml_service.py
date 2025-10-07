"""
ML Service for Property Price Prediction
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, r2_score
import joblib
import os
import json
from datetime import datetime
from app import db
from app.models import Property, PropertyPrice, PropertyFeatures, MLPricePrediction

class PropertyPricePredictor:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_columns = [
            'area', 'bathrooms', 'age', 'condition_score', 'renovation_year',
            'proximity_schools', 'proximity_hospitals', 'proximity_transport',
            'neighborhood_rating', 'market_condition', 'seasonality_factor'
        ]
        self.model_path = 'app/static/models/property_price_model.pkl'
        self.scaler_path = 'app/static/models/property_price_scaler.pkl'
        self.load_model()
    
    def load_model(self):
        """Load the trained ML model and scaler"""
        try:
            if os.path.exists(self.model_path) and os.path.exists(self.scaler_path):
                self.model = joblib.load(self.model_path)
                self.scaler = joblib.load(self.scaler_path)
            else:
                # Initialize with a basic model if no trained model exists
                self.model = RandomForestRegressor(n_estimators=100, random_state=42)
                self.scaler = StandardScaler()
        except Exception as e:
            print(f"Error loading model: {e}")
            self.model = RandomForestRegressor(n_estimators=100, random_state=42)
            self.scaler = StandardScaler()
    
    def save_model(self):
        """Save the trained model and scaler"""
        try:
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            joblib.dump(self.model, self.model_path)
            joblib.dump(self.scaler, self.scaler_path)
        except Exception as e:
            print(f"Error saving model: {e}")
    
    def prepare_features(self, property_data):
        """Prepare features for ML model prediction"""
        features = {}
        
        # Basic property features
        features['area'] = float(property_data.get('area', 0))
        features['bathrooms'] = int(property_data.get('bathrooms', 0))
        
        # Property age (calculate from construction year or use provided age)
        if 'age' in property_data:
            features['age'] = int(property_data['age'])
        else:
            features['age'] = 10  # Default age
        
        # Condition score (1-10)
        features['condition_score'] = int(property_data.get('condition_score', 7))
        
        # Renovation year
        features['renovation_year'] = int(property_data.get('renovation_year', 0))
        
        # Location features (proximity to amenities in km)
        features['proximity_schools'] = float(property_data.get('proximity_schools', 2.0))
        features['proximity_hospitals'] = float(property_data.get('proximity_hospitals', 3.0))
        features['proximity_transport'] = float(property_data.get('proximity_transport', 1.5))
        
        # Neighborhood rating (1-10)
        features['neighborhood_rating'] = int(property_data.get('neighborhood_rating', 7))
        
        # Market conditions
        features['market_condition'] = float(property_data.get('market_condition', 1.0))
        
        # Seasonality factor
        current_month = datetime.now().month
        features['seasonality_factor'] = self._get_seasonality_factor(current_month)
        
        return features
    
    def _get_seasonality_factor(self, month):
        """Get seasonality factor based on month"""
        # Spring (Mar-May): 1.1, Summer (Jun-Aug): 1.0, Fall (Sep-Nov): 0.9, Winter (Dec-Feb): 0.8
        if month in [3, 4, 5]:
            return 1.1
        elif month in [6, 7, 8]:
            return 1.0
        elif month in [9, 10, 11]:
            return 0.9
        else:
            return 0.8
    
    def predict_price(self, property_data):
        """Predict property price using ML model"""
        try:
            # Prepare features
            features = self.prepare_features(property_data)
            
            # Convert to DataFrame
            feature_df = pd.DataFrame([features])
            
            # Ensure all required columns are present
            for col in self.feature_columns:
                if col not in feature_df.columns:
                    feature_df[col] = 0
            
            # Reorder columns to match training data
            feature_df = feature_df[self.feature_columns]
            
            # Scale features
            if hasattr(self.scaler, 'mean_'):
                scaled_features = self.scaler.transform(feature_df)
            else:
                # If scaler not fitted, use raw features
                scaled_features = feature_df.values
            
            # Make prediction
            if self.model is not None:
                prediction = self.model.predict(scaled_features)[0]
                confidence = self._calculate_confidence(scaled_features[0])
            else:
                # Fallback to simple heuristic if no model
                prediction = self._heuristic_price(features)
                confidence = 0.5
            
            return {
                'predicted_price': max(0, prediction),
                'confidence_score': confidence,
                'features_used': features,
                'model_version': '1.0'
            }
            
        except Exception as e:
            print(f"Error in prediction: {e}")
            # Fallback to heuristic pricing
            features = self.prepare_features(property_data)
            return {
                'predicted_price': self._heuristic_price(features),
                'confidence_score': 0.3,
                'features_used': features,
                'model_version': 'heuristic'
            }
    
    def _heuristic_price(self, features):
        """Fallback heuristic pricing when ML model is not available - Zimbabwean market"""
        # Zimbabwean property pricing ranges (in USD)
        base_price = 25000  # Base price for basic property in Zimbabwe
        
        # Area factor (per sqm in Zimbabwe)
        area_factor = features['area'] * 150  # $150 per sqm average
        
        # Bathroom factor
        bathroom_factor = features['bathrooms'] * 3000  # $3,000 per bathroom
        
        # Condition factor
        condition_factor = features['condition_score'] * 2000  # Up to $20,000 for perfect condition
        
        # Location factor (neighborhood premium)
        location_factor = features['neighborhood_rating'] * 5000  # Up to $50,000 for best location
        
        # Market condition factor (Zimbabwe market volatility)
        market_factor = features['market_condition']
        
        # Seasonality factor
        seasonality_factor = features['seasonality_factor']
        
        # Calculate base price with features
        base_calculated = base_price + area_factor + bathroom_factor + condition_factor + location_factor
        
        # Apply market and seasonality factors
        total_price = base_calculated * market_factor * seasonality_factor
        
        # Ensure price is within realistic Zimbabwean ranges
        min_price = 15000   # Minimum property price in Zimbabwe
        max_price = 200000  # Maximum luxury property price in Zimbabwe
        
        return max(min_price, min(max_price, total_price))
    
    def _calculate_confidence(self, features):
        """Calculate confidence score for prediction"""
        try:
            # Simple confidence calculation based on feature completeness and model performance
            if hasattr(self.model, 'feature_importances_'):
                # Use feature importance to calculate confidence
                importance_scores = self.model.feature_importances_
                weighted_confidence = np.sum(importance_scores * np.abs(features))
                confidence = min(1.0, max(0.1, weighted_confidence / np.sum(importance_scores)))
            else:
                confidence = 0.7  # Default confidence
            
            return confidence
        except:
            return 0.5
    
    def get_feature_importance(self):
        """Get feature importance from the trained model"""
        if hasattr(self.model, 'feature_importances_'):
            importance_dict = dict(zip(self.feature_columns, self.model.feature_importances_))
            return sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)
        return []
    
    def train_model(self, new_data=None):
        """Train the ML model with available data"""
        try:
            # Get training data from database
            training_data = self._get_training_data()
            
            if len(training_data) < 10:  # Need minimum data for training
                return False, "Insufficient training data"
            
            # Prepare features and targets
            X = training_data[self.feature_columns]
            y = training_data['sale_price']
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train model
            self.model.fit(X_train_scaled, y_train)
            
            # Evaluate model
            y_pred = self.model.predict(X_test_scaled)
            mae = mean_absolute_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)
            
            # Save model
            self.save_model()
            
            return True, f"Model trained successfully. MAE: {mae:.2f}, R²: {r2:.2f}"
            
        except Exception as e:
            return False, f"Training failed: {str(e)}"
    
    def _get_training_data(self):
        """Get training data from database"""
        try:
            # Get properties with actual sale prices
            properties = db.session.query(Property, PropertyPrice, PropertyFeatures).join(
                PropertyPrice, Property.id == PropertyPrice.property_id
            ).outerjoin(
                PropertyFeatures, Property.id == PropertyFeatures.property_id
            ).filter(
                Property.status == 'sold'
            ).all()
            
            training_data = []
            for prop, price, features in properties:
                if features:
                    data_point = {
                        'area': float(prop.area),
                        'bathrooms': int(prop.bathrooms),
                        'age': features.age or 10,
                        'condition_score': features.condition_score or 7,
                        'renovation_year': features.renovation_year or 0,
                        'proximity_schools': features.proximity_schools or 2.0,
                        'proximity_hospitals': features.proximity_hospitals or 3.0,
                        'proximity_transport': features.proximity_transport or 1.5,
                        'neighborhood_rating': features.neighborhood_rating or 7,
                        'market_condition': 1.0,  # Default
                        'seasonality_factor': 1.0,  # Default
                        'sale_price': float(price.amount)
                    }
                    training_data.append(data_point)
            
            return pd.DataFrame(training_data)
            
        except Exception as e:
            print(f"Error getting training data: {e}")
            return pd.DataFrame()
    
    def store_prediction(self, property_id, prediction_result):
        """Store ML prediction in database"""
        try:
            prediction = MLPricePrediction(
                property_id=property_id,
                predicted_price=prediction_result['predicted_price'],
                confidence_score=prediction_result['confidence_score'],
                model_version=prediction_result['model_version'],
                features_used=json.dumps(prediction_result['features_used']),
                prediction_date=datetime.utcnow()
            )
            db.session.add(prediction)
            db.session.commit()
            return True
        except Exception as e:
            print(f"Error storing prediction: {e}")
            return False
    
    def update_actual_price(self, property_id, actual_price):
        """Update prediction with actual sale price for model improvement"""
        try:
            prediction = MLPricePrediction.query.filter_by(property_id=property_id).first()
            if prediction:
                prediction.actual_sale_price = actual_price
                db.session.commit()
                return True
            return False
        except Exception as e:
            print(f"Error updating actual price: {e}")
            return False

# Global instance
price_predictor = PropertyPricePredictor()
