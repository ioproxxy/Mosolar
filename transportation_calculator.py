"""
Transportation Cost Calculator for Mo Solar Technologies
Calculates delivery costs from company headquarters to customer addresses
"""

import math
import requests
from models import TransportationRate, Product
from decimal import Decimal

# Company headquarters coordinates
COMPANY_LAT = -1.284421
COMPANY_LNG = 36.828621

def calculate_distance(customer_lat, customer_lng):
    """
    Calculate distance between company headquarters and customer address using Haversine formula
    Returns distance in kilometers
    """
    # Convert latitude and longitude from degrees to radians
    lat1_rad = math.radians(COMPANY_LAT)
    lng1_rad = math.radians(COMPANY_LNG)
    lat2_rad = math.radians(customer_lat)
    lng2_rad = math.radians(customer_lng)
    
    # Haversine formula
    dlat = lat2_rad - lat1_rad
    dlng = lng2_rad - lng1_rad
    
    a = (math.sin(dlat / 2) ** 2 + 
         math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlng / 2) ** 2)
    c = 2 * math.asin(math.sqrt(a))
    
    # Earth's radius in kilometers
    earth_radius = 6371
    
    # Calculate distance
    distance = earth_radius * c
    return round(distance, 2)

def geocode_address(address_string):
    """
    Convert address string to coordinates using Nominatim (OpenStreetMap) geocoding
    Returns (latitude, longitude) tuple or None if not found
    """
    try:
        # Use Nominatim API for geocoding (free, no API key required)
        url = "https://nominatim.openstreetmap.org/search"
        params = {
            'q': f"{address_string}, Kenya",
            'format': 'json',
            'limit': 1,
            'countrycodes': 'ke'  # Restrict to Kenya
        }
        
        headers = {
            'User-Agent': 'Mo Solar Technologies Transportation Calculator'
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if data:
            lat = float(data[0]['lat'])
            lng = float(data[0]['lon'])
            return (lat, lng)
        else:
            return None
            
    except Exception as e:
        print(f"Geocoding error: {e}")
        return None

def estimate_package_weight(cart_items):
    """
    Calculate total estimated weight of cart items
    Returns weight in kilograms
    """
    total_weight = 0
    
    for item in cart_items:
        if hasattr(item, 'product'):
            # Database cart item
            product_weight = float(item.product.weight_kg or 1.0)
            total_weight += product_weight * item.quantity
        else:
            # Session cart item
            product = Product.query.get(item.get('product_id'))
            if product:
                product_weight = float(product.weight_kg or 1.0)
                total_weight += product_weight * item.get('quantity', 1)
    
    return round(total_weight, 2)

def calculate_transportation_options(customer_address, cart_items):
    """
    Calculate transportation costs for all available vehicle types
    Returns list of transportation options with costs
    """
    # Geocode customer address
    coordinates = geocode_address(customer_address)
    if not coordinates:
        # Fallback: use average distance for Nairobi area (15km)
        distance_km = 15.0
        geocoding_success = False
    else:
        customer_lat, customer_lng = coordinates
        distance_km = calculate_distance(customer_lat, customer_lng)
        geocoding_success = True
    
    # Calculate package weight
    package_weight = estimate_package_weight(cart_items)
    
    # Get all active transportation rates
    transportation_rates = TransportationRate.query.filter_by(is_active=True).all()
    
    options = []
    
    for rate in transportation_rates:
        # Check if vehicle can handle the weight
        can_deliver = package_weight <= rate.max_weight
        
        if can_deliver:
            # Calculate cost using the model's method
            cost = rate.calculate_cost(distance_km, package_weight)
            
            options.append({
                'vehicle_type': rate.vehicle_type,
                'vehicle_name': rate.vehicle_type.title(),
                'description': rate.description,
                'max_weight': rate.max_weight,
                'max_volume': float(rate.max_volume) if rate.max_volume else None,
                'distance_km': distance_km,
                'package_weight': package_weight,
                'base_rate': float(rate.base_rate),
                'rate_per_km': float(rate.rate_per_km),
                'total_cost': round(cost, 2) if cost else 0,
                'geocoding_success': geocoding_success,
                'can_deliver': True
            })
        else:
            # Vehicle cannot handle the weight
            options.append({
                'vehicle_type': rate.vehicle_type,
                'vehicle_name': rate.vehicle_type.title(),
                'description': rate.description,
                'max_weight': rate.max_weight,
                'max_volume': float(rate.max_volume) if rate.max_volume else None,
                'distance_km': distance_km,
                'package_weight': package_weight,
                'base_rate': float(rate.base_rate),
                'rate_per_km': float(rate.rate_per_km),
                'total_cost': 0,
                'geocoding_success': geocoding_success,
                'can_deliver': False,
                'reason': f'Package too heavy ({package_weight}kg > {rate.max_weight}kg max)'
            })
    
    # Sort by cost (available options first, then by price)
    options.sort(key=lambda x: (not x['can_deliver'], x['total_cost']))
    
    return options

def get_recommended_vehicle(cart_items, customer_address=None):
    """
    Get the most cost-effective vehicle recommendation for given cart items
    """
    if customer_address:
        options = calculate_transportation_options(customer_address, cart_items)
        available_options = [opt for opt in options if opt['can_deliver']]
        
        if available_options:
            return available_options[0]  # Cheapest available option
    
    # Fallback: recommend based on weight only
    package_weight = estimate_package_weight(cart_items)
    
    rates = TransportationRate.query.filter_by(is_active=True).order_by(
        TransportationRate.base_rate
    ).all()
    
    for rate in rates:
        if package_weight <= rate.max_weight:
            return {
                'vehicle_type': rate.vehicle_type,
                'vehicle_name': rate.vehicle_type.title(),
                'description': rate.description,
                'estimated_cost': float(rate.base_rate) + (15 * float(rate.rate_per_km))  # Estimate for 15km
            }
    
    return None

def initialize_transportation_rates():
    """Initialize default transportation rates if they don't exist"""
    from app import db
    
    # Check if rates already exist
    if TransportationRate.query.first():
        return
    
    # Create default transportation rates
    rates = [
        {
            'vehicle_type': 'motorbike',
            'base_rate': Decimal('200.00'),  # KSh 200 base cost
            'rate_per_km': Decimal('25.00'),  # KSh 25 per km
            'max_weight': 15,  # 15kg max
            'max_volume': Decimal('0.1'),  # 0.1 cubic meters
            'description': 'Quick delivery for small solar accessories and lightweight items. Ideal for urban areas.'
        },
        {
            'vehicle_type': 'van',
            'base_rate': Decimal('500.00'),  # KSh 500 base cost
            'rate_per_km': Decimal('45.00'),  # KSh 45 per km
            'max_weight': 500,  # 500kg max
            'max_volume': Decimal('3.0'),  # 3 cubic meters
            'description': 'Standard delivery for solar panels, inverters, and medium-sized installations.'
        },
        {
            'vehicle_type': 'lorry',
            'base_rate': Decimal('1000.00'),  # KSh 1000 base cost
            'rate_per_km': Decimal('80.00'),  # KSh 80 per km
            'max_weight': 2000,  # 2000kg (2 tons) max
            'max_volume': Decimal('10.0'),  # 10 cubic meters
            'description': 'Heavy-duty delivery for complete solar systems, water heaters, and large installations.'
        }
    ]
    
    for rate_data in rates:
        rate = TransportationRate(**rate_data)
        db.session.add(rate)
    
    db.session.commit()
    print("Transportation rates initialized successfully")