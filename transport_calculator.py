"""
Transport Cost Calculator for Mo Solar Technologies
Calculates delivery costs from headquarters to customer locations
"""
import requests
import json
from decimal import Decimal
from models import TransportCost, Order, db
from app import app

# Company headquarters coordinates
COMPANY_HEADQUARTERS = {
    'lat': -1.284421,
    'lng': 36.828621,
    'address': 'CBD, Sheikh Karume Road, Young Business Center, Ground Floor, Shop 13'
}

# Transport rates per kilometer (KES) based on 2025 Kenya market research
TRANSPORT_RATES = {
    'motorbike': {
        'cost_per_km': Decimal('20.00'),  # Average between petrol (15-25) and premium service
        'base_fee': Decimal('150.00'),     # Minimum charge
        'fuel_efficiency': 30,             # km per liter
        'fuel_price_per_liter': Decimal('180.00'),  # Current petrol price in Kenya
        'driver_fee_per_hour': Decimal('300.00'),
        'max_weight': 50,                  # kg
        'description': 'Motorbike delivery (Boda Boda) - Fast, ideal for small packages'
    },
    'car': {
        'cost_per_km': Decimal('45.00'),   # Mid-range car service
        'base_fee': Decimal('300.00'),     # Minimum charge
        'fuel_efficiency': 12,             # km per liter
        'fuel_price_per_liter': Decimal('180.00'),
        'driver_fee_per_hour': Decimal('500.00'),
        'max_weight': 200,                 # kg
        'description': 'Car delivery - Secure transport for medium-sized orders'
    },
    'van': {
        'cost_per_km': Decimal('65.00'),   # Van/truck service
        'base_fee': Decimal('500.00'),     # Minimum charge
        'fuel_efficiency': 8,              # km per liter
        'fuel_price_per_liter': Decimal('180.00'),
        'driver_fee_per_hour': Decimal('800.00'),
        'max_weight': 1000,                # kg
        'description': 'Van delivery - Large capacity for bulk orders and solar installations'
    }
}

def get_distance_to_location(destination_address, destination_city):
    """
    Calculate distance from company headquarters to destination using Google Maps API
    For demo purposes, we'll use approximate calculations based on Nairobi locations
    """
    # In production, this would use Google Maps Distance Matrix API
    # For now, we'll estimate based on common Nairobi delivery distances
    
    # Basic distance estimation for common Nairobi areas
    distance_estimates = {
        'westlands': 12.5,
        'karen': 18.0,
        'kileleshwa': 8.5,
        'lavington': 10.0,
        'kilimani': 6.0,
        'south b': 15.0,
        'south c': 16.0,
        'langata': 20.0,
        'kasarani': 25.0,
        'roysambu': 22.0,
        'thika': 45.0,
        'kikuyu': 30.0,
        'ngong': 35.0,
        'embakasi': 18.0,
        'donholm': 16.0,
        'buruburu': 14.0,
        'umoja': 13.0,
        'kayole': 20.0,
        'githurai': 28.0,
        'ruiru': 35.0
    }
    
    # Try to match destination with known areas
    destination_lower = destination_address.lower() + ' ' + destination_city.lower()
    
    for area, distance in distance_estimates.items():
        if area in destination_lower:
            return distance
    
    # Default distance for unknown Nairobi locations (average residential delivery)
    return 15.0

def calculate_transport_cost(order_id, vehicle_type='motorbike'):
    """
    Calculate transport cost for a specific order and vehicle type
    """
    # Get order details
    order = Order.query.get(order_id)
    if not order:
        raise ValueError(f"Order {order_id} not found")
    
    # Get distance to destination
    distance_km = get_distance_to_location(order.shipping_address, order.shipping_city)
    distance_decimal = Decimal(str(distance_km))
    
    # Get transport rates for vehicle type
    if vehicle_type not in TRANSPORT_RATES:
        raise ValueError(f"Unknown vehicle type: {vehicle_type}")
    
    rates = TRANSPORT_RATES[vehicle_type]
    
    # Calculate costs
    distance_cost = distance_decimal * rates['cost_per_km']
    base_fee = rates['base_fee']
    
    # Calculate fuel cost
    fuel_needed = distance_decimal / rates['fuel_efficiency']
    fuel_cost = fuel_needed * rates['fuel_price_per_liter']
    
    # Estimate delivery time (assuming 30 km/h average speed in Nairobi)
    delivery_time_hours = distance_decimal / Decimal('30.0')
    if delivery_time_hours < Decimal('1.0'):
        delivery_time_hours = Decimal('1.0')  # Minimum 1 hour charge
    
    driver_fee = delivery_time_hours * rates['driver_fee_per_hour']
    
    # Calculate total cost (distance + base fee, fuel and driver included in per-km rate)
    total_cost = max(distance_cost + base_fee, base_fee)
    
    # Add additional charges for longer distances
    additional_charges = Decimal('0.00')
    if distance_decimal > 25:  # Long distance surcharge
        additional_charges = distance_decimal * Decimal('5.00')
    
    total_cost += additional_charges
    
    return {
        'vehicle_type': vehicle_type,
        'distance_km': distance_decimal,
        'cost_per_km': rates['cost_per_km'],
        'total_cost': total_cost,
        'fuel_cost': fuel_cost,
        'driver_fee': driver_fee,
        'additional_charges': additional_charges,
        'base_fee': base_fee,
        'description': rates['description'],
        'max_weight': rates['max_weight'],
        'route_details': json.dumps({
            'origin': COMPANY_HEADQUARTERS,
            'destination': {
                'address': order.shipping_address,
                'city': order.shipping_city,
                'country': order.shipping_country,
                'postal_code': order.shipping_postal_code
            },
            'estimated_time_hours': float(delivery_time_hours)
        })
    }

def save_transport_cost(order_id, vehicle_type='motorbike'):
    """
    Calculate and save transport cost to database
    """
    cost_data = calculate_transport_cost(order_id, vehicle_type)
    
    # Check if transport cost already exists for this order and vehicle
    existing_cost = TransportCost.query.filter_by(
        order_id=order_id, 
        vehicle_type=vehicle_type
    ).first()
    
    if existing_cost:
        # Update existing record
        for key, value in cost_data.items():
            if hasattr(existing_cost, key):
                setattr(existing_cost, key, value)
    else:
        # Create new record
        transport_cost = TransportCost(
            order_id=order_id,
            **cost_data
        )
        db.session.add(transport_cost)
    
    db.session.commit()
    return cost_data

def get_all_transport_options(order_id):
    """
    Get transport cost for all vehicle types for a given order
    """
    options = {}
    for vehicle_type in TRANSPORT_RATES.keys():
        try:
            options[vehicle_type] = calculate_transport_cost(order_id, vehicle_type)
        except Exception as e:
            options[vehicle_type] = {'error': str(e)}
    
    return options

def recommend_vehicle_type(order_total_amount, estimated_weight=None):
    """
    Recommend the best vehicle type based on order value and weight
    """
    order_value = float(order_total_amount)
    
    # High-value orders (above KES 50,000) should use car or van for security
    if order_value > 50000:
        return 'van' if estimated_weight and estimated_weight > 200 else 'car'
    
    # Medium-value orders (KES 10,000 - 50,000) can use car
    elif order_value > 10000:
        return 'car' if estimated_weight and estimated_weight > 50 else 'motorbike'
    
    # Low-value orders can use motorbike
    else:
        return 'motorbike'