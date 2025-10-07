#!/usr/bin/env python3
"""
Script to populate default amenities in the database
"""

from app import create_app, db
from app.models import Amenity

def populate_amenities():
    """Add default amenities to the database"""
    
    default_amenities = [
        # Indoor Amenities
        {'name': 'Air Conditioning', 'category': 'indoor', 'icon': 'fas fa-snowflake', 'description': 'Central air conditioning system'},
        {'name': 'Heating', 'category': 'indoor', 'icon': 'fas fa-thermometer-half', 'description': 'Central heating system'},
        {'name': 'Fireplace', 'category': 'indoor', 'icon': 'fas fa-fire', 'description': 'Wood or gas fireplace'},
        {'name': 'Hardwood Floors', 'category': 'indoor', 'icon': 'fas fa-th-large', 'description': 'Hardwood flooring throughout'},
        {'name': 'Carpet', 'category': 'indoor', 'icon': 'fas fa-square', 'description': 'Carpeted flooring'},
        {'name': 'Walk-in Closet', 'category': 'indoor', 'icon': 'fas fa-tshirt', 'description': 'Spacious walk-in closet'},
        {'name': 'Laundry Room', 'category': 'indoor', 'icon': 'fas fa-tshirt', 'description': 'Dedicated laundry room'},
        {'name': 'Storage Room', 'category': 'indoor', 'icon': 'fas fa-box', 'description': 'Additional storage space'},
        
        # Kitchen Amenities
        {'name': 'Granite Countertops', 'category': 'kitchen', 'icon': 'fas fa-utensils', 'description': 'Granite kitchen countertops'},
        {'name': 'Stainless Steel Appliances', 'category': 'kitchen', 'icon': 'fas fa-blender', 'description': 'Modern stainless steel appliances'},
        {'name': 'Island', 'category': 'kitchen', 'icon': 'fas fa-utensils', 'description': 'Kitchen island with seating'},
        {'name': 'Pantry', 'category': 'kitchen', 'icon': 'fas fa-shopping-basket', 'description': 'Walk-in pantry'},
        {'name': 'Dishwasher', 'category': 'kitchen', 'icon': 'fas fa-utensils', 'description': 'Built-in dishwasher'},
        {'name': 'Garbage Disposal', 'category': 'kitchen', 'icon': 'fas fa-trash', 'description': 'Garbage disposal unit'},
        
        # Bathroom Amenities
        {'name': 'Jacuzzi', 'category': 'bathroom', 'icon': 'fas fa-hot-tub', 'description': 'Jacuzzi or hot tub'},
        {'name': 'Double Vanity', 'category': 'bathroom', 'icon': 'fas fa-bath', 'description': 'Double sink vanity'},
        {'name': 'Walk-in Shower', 'category': 'bathroom', 'icon': 'fas fa-shower', 'description': 'Spacious walk-in shower'},
        {'name': 'Soaking Tub', 'category': 'bathroom', 'icon': 'fas fa-bath', 'description': 'Deep soaking bathtub'},
        {'name': 'Heated Floors', 'category': 'bathroom', 'icon': 'fas fa-thermometer-quarter', 'description': 'Heated bathroom floors'},
        
        # Outdoor Amenities
        {'name': 'Swimming Pool', 'category': 'outdoor', 'icon': 'fas fa-swimming-pool', 'description': 'Private swimming pool'},
        {'name': 'Hot Tub', 'category': 'outdoor', 'icon': 'fas fa-hot-tub', 'description': 'Outdoor hot tub'},
        {'name': 'Garden', 'category': 'outdoor', 'icon': 'fas fa-seedling', 'description': 'Landscaped garden'},
        {'name': 'Patio', 'category': 'outdoor', 'icon': 'fas fa-umbrella', 'description': 'Outdoor patio or deck'},
        {'name': 'Balcony', 'category': 'outdoor', 'icon': 'fas fa-building', 'description': 'Private balcony'},
        {'name': 'Garage', 'category': 'outdoor', 'icon': 'fas fa-car', 'description': 'Attached or detached garage'},
        {'name': 'Driveway', 'category': 'outdoor', 'icon': 'fas fa-road', 'description': 'Private driveway'},
        {'name': 'Fence', 'category': 'outdoor', 'icon': 'fas fa-border-all', 'description': 'Privacy fence'},
        {'name': 'Shed', 'category': 'outdoor', 'icon': 'fas fa-home', 'description': 'Storage shed'},
        
        # Security Amenities
        {'name': 'Security System', 'category': 'security', 'icon': 'fas fa-shield-alt', 'description': 'Home security system'},
        {'name': 'Alarm System', 'category': 'security', 'icon': 'fas fa-bell', 'description': 'Burglar alarm system'},
        {'name': 'Security Cameras', 'category': 'security', 'icon': 'fas fa-video', 'description': 'Security camera system'},
        {'name': 'Gated Community', 'category': 'security', 'icon': 'fas fa-lock', 'description': 'Gated community access'},
        {'name': 'Intercom', 'category': 'security', 'icon': 'fas fa-microphone', 'description': 'Intercom system'},
        
        # Living Space Amenities
        {'name': 'High Ceilings', 'category': 'living', 'icon': 'fas fa-arrows-alt-v', 'description': 'High or vaulted ceilings'},
        {'name': 'Open Floor Plan', 'category': 'living', 'icon': 'fas fa-expand-arrows-alt', 'description': 'Open concept floor plan'},
        {'name': 'Bay Windows', 'category': 'living', 'icon': 'fas fa-window-maximize', 'description': 'Bay or picture windows'},
        {'name': 'Skylights', 'category': 'living', 'icon': 'fas fa-sun', 'description': 'Natural skylights'},
        {'name': 'Built-in Shelving', 'category': 'living', 'icon': 'fas fa-books', 'description': 'Built-in bookshelves or storage'},
        
        # Utility Amenities
        {'name': 'Solar Panels', 'category': 'utility', 'icon': 'fas fa-solar-panel', 'description': 'Solar panel system'},
        {'name': 'Generator', 'category': 'utility', 'icon': 'fas fa-bolt', 'description': 'Backup generator'},
        {'name': 'Well Water', 'category': 'utility', 'icon': 'fas fa-tint', 'description': 'Private well water system'},
        {'name': 'Septic System', 'category': 'utility', 'icon': 'fas fa-recycle', 'description': 'Private septic system'},
        {'name': 'Propane', 'category': 'utility', 'icon': 'fas fa-fire', 'description': 'Propane heating or cooking'},
    ]
    
    app = create_app()
    
    with app.app_context():
        # Check if amenities already exist
        existing_count = Amenity.query.count()
        if existing_count > 0:
            print(f"Found {existing_count} existing amenities. Skipping population.")
            return
        
        print("Adding default amenities...")
        
        for amenity_data in default_amenities:
            amenity = Amenity(
                name=amenity_data['name'],
                category=amenity_data['category'],
                icon=amenity_data['icon'],
                description=amenity_data['description']
            )
            db.session.add(amenity)
        
        db.session.commit()
        print(f"Successfully added {len(default_amenities)} amenities!")

if __name__ == '__main__':
    populate_amenities()
