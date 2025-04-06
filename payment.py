import os
import logging
import requests
import uuid
import random
import time
import json
from datetime import datetime
from decimal import Decimal
from flask import url_for, request
from app import app
from models import Order, OrderItem

logger = logging.getLogger(__name__)

# M-Pesa API configuration (For future Daraja API integration)
MPESA_API_KEY = os.environ.get('MPESA_API_KEY', '')
MPESA_API_SECRET = os.environ.get('MPESA_API_SECRET', '')
MPESA_BUSINESS_SHORT_CODE = os.environ.get('MPESA_BUSINESS_SHORT_CODE', '174379')  # Lipa Na M-Pesa Online Shortcode
MPESA_PASSKEY = os.environ.get('MPESA_PASSKEY', '')
MPESA_CALLBACK_URL = os.environ.get('MPESA_CALLBACK_URL', 'https://example.com/mpesa/callback')
MPESA_API_URL = os.environ.get('MPESA_API_URL', 'https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest')

# Airtel Money API configuration (For future API integration)
AIRTEL_API_KEY = os.environ.get('AIRTEL_API_KEY', '')
AIRTEL_API_SECRET = os.environ.get('AIRTEL_API_SECRET', '')
AIRTEL_API_URL = os.environ.get('AIRTEL_API_URL', 'https://sandbox.airtel.africa/merchant/v1/payments')

# Card payment configuration
STRIPE_SECRET_KEY = os.environ.get('STRIPE_SECRET_KEY', '')
USE_STRIPE = STRIPE_SECRET_KEY != ''

def generate_transaction_id():
    """Generate a unique transaction ID"""
    return f"TRX-{uuid.uuid4().hex[:8].upper()}-{int(time.time())}"

def process_mpesa_payment(order, phone_number):
    """
    Process M-Pesa payment for an order.
    This is a simulation of the M-Pesa payment process.
    In a production environment, this would integrate with the Daraja API.
    
    Args:
        order: The Order object
        phone_number: Customer's phone number for M-Pesa payment
        
    Returns:
        dict: Result of the payment processing
    """
    logger.info(f"Processing M-Pesa payment for order {order.id} with phone number {phone_number}")
    
    try:
        # Normalize phone number - remove leading zeros, spaces, plus signs
        # Then ensure it has the Kenya country code prefix
        phone = phone_number.strip().replace(' ', '')
        if phone.startswith('+'):
            phone = phone[1:]
        if phone.startswith('0'):
            phone = '254' + phone[1:]
        if not phone.startswith('254'):
            phone = '254' + phone
            
        # In a real implementation with Daraja API, we would:
        # 1. Generate auth token
        # 2. Create timestamp and password
        # 3. Make an STK Push request to initiate payment
        # 4. Process the callback from M-Pesa
        
        # For simulation, create a realistic transaction reference
        time.sleep(1)  # Simulate network delay
        transaction_id = f"{random.randint(100000, 999999)}{time.strftime('%y%m%d%H%M%S')}"
        reference = f"MPESA{transaction_id}"
        
        # Simulate successful payment (randomly fail 10% of the time in development)
        success = random.random() > 0.1  # 90% success rate for testing
        
        if success:
            return {
                'success': True,
                'reference': reference,
                'message': 'Payment processed successfully',
                'transaction_date': time.strftime("%Y%m%d%H%M%S"),
                'phone_number': phone
            }
        else:
            return {
                'success': False,
                'message': 'Payment request failed. Please try again.',
                'error_code': 'MPESA_REQ_FAILED'
            }
    except Exception as e:
        logger.error(f"Error processing M-Pesa payment: {e}")
        return {
            'success': False,
            'message': f"Payment processing failed: {str(e)}",
            'error_code': 'SYSTEM_ERROR'
        }


def process_airtel_payment(order, phone_number):
    """
    Process Airtel Money payment for an order.
    This is a simulation of the Airtel Money payment process.
    
    Args:
        order: The Order object
        phone_number: Customer's phone number for Airtel Money payment
        
    Returns:
        dict: Result of the payment processing
    """
    logger.info(f"Processing Airtel Money payment for order {order.id} with phone number {phone_number}")
    
    try:
        # Normalize phone number for Airtel format
        phone = phone_number.strip().replace(' ', '')
        if phone.startswith('+'):
            phone = phone[1:]
        if phone.startswith('0'):
            phone = '254' + phone[1:]
        if not phone.startswith('254'):
            phone = '254' + phone
        
        # In a real implementation with Airtel Money API, we would:
        # 1. Authenticate and get a token
        # 2. Initiate a payment request
        # 3. Check transaction status
        
        # For simulation, generate a realistic reference
        time.sleep(1)  # Simulate network delay
        transaction_id = f"{random.randint(100000, 999999)}{time.strftime('%y%m%d%H%M%S')}"
        reference = f"AIRTEL{transaction_id}"
        
        # Simulate successful payment (randomly fail 10% of the time in development)
        success = random.random() > 0.1  # 90% success rate for testing
        
        if success:
            return {
                'success': True,
                'reference': reference,
                'message': 'Payment processed successfully',
                'transaction_date': time.strftime("%Y%m%d%H%M%S"),
                'phone_number': phone
            }
        else:
            return {
                'success': False,
                'message': 'Payment request failed. Please try again.',
                'error_code': 'AIRTEL_REQ_FAILED'
            }
    except Exception as e:
        logger.error(f"Error processing Airtel Money payment: {e}")
        return {
            'success': False,
            'message': f"Payment processing failed: {str(e)}",
            'error_code': 'SYSTEM_ERROR'
        }


def process_card_payment(order, card_data=None):
    """
    Process card payment for an order.
    If Stripe is configured, this will use Stripe's API.
    Otherwise, it will use a mock implementation.
    
    Args:
        order: The Order object
        card_data: Optional dictionary containing card details
        
    Returns:
        dict: Result of the payment processing
    """
    logger.info(f"Processing card payment for order {order.id}")
    
    try:
        if USE_STRIPE:
            # This section would integrate with Stripe if the API key is provided
            # For now, we'll just log that we would use Stripe
            logger.info("Would use Stripe for processing, but using mock implementation")
            
            # Import stripe here to avoid issues if not installed
            try:
                import stripe
                stripe.api_key = STRIPE_SECRET_KEY
                
                # In a real implementation, we would:
                # 1. Create a payment intent or checkout session
                # 2. Process the payment
                # 3. Handle the webhook or response
                
                logger.info("Stripe is configured, but using mock implementation for demo")
            except ImportError:
                logger.warning("Stripe package not installed, using mock implementation")
        
        # Simulate processing delay
        time.sleep(1.5)
        
        # Generate a mock transaction reference
        reference = f"CARD-{generate_transaction_id()}"
        
        # For development, randomly fail 10% of the time
        success = random.random() > 0.1  # 90% success rate
        
        # In production with real Stripe integration, use success = True
        # success = True
        
        if success:
            return {
                'success': True,
                'reference': reference,
                'message': 'Card payment processed successfully',
                'transaction_date': time.strftime("%Y%m%d%H%M%S"),
                'card_last4': '4242' if card_data and 'card_number' in card_data else None
            }
        else:
            return {
                'success': False,
                'message': 'Payment failed. Please check your card details and try again.',
                'error_code': 'CARD_PAYMENT_FAILED'
            }
    except Exception as e:
        logger.error(f"Error processing card payment: {e}")
        return {
            'success': False,
            'message': f"Payment processing failed: {str(e)}",
            'error_code': 'SYSTEM_ERROR'
        }


# Function to validate card details (for client-side validation)
def validate_card_details(card_number, expiry, cvv, card_holder):
    """
    Validate card details for basic format checks.
    This is for demonstration purposes only.
    
    Args:
        card_number: Card number (spaces will be removed)
        expiry: Expiry date in MM/YY format
        cvv: CVV code
        card_holder: Name of the card holder
        
    Returns:
        tuple: (is_valid, error_message)
    """
    # Remove spaces from card number
    card_number = card_number.replace(' ', '')
    
    # Check card number length and that it contains only digits
    if not card_number.isdigit() or len(card_number) < 13 or len(card_number) > 19:
        return False, "Invalid card number format"
    
    # Check expiry date format (MM/YY)
    if not expiry or len(expiry) != 5 or expiry[2] != '/':
        return False, "Invalid expiry date format. Use MM/YY"
    
    month, year = expiry.split('/')
    
    try:
        month = int(month)
        year = int('20' + year)  # Convert YY to YYYY
        
        # Check that the month is valid (1-12)
        if month < 1 or month > 12:
            return False, "Invalid month"
        
        # Check that the expiry date is in the future
        current_year = datetime.now().year
        current_month = datetime.now().month
        
        if year < current_year or (year == current_year and month < current_month):
            return False, "Card has expired"
    except ValueError:
        return False, "Invalid expiry date"
    
    # Check CVV (3-4 digits)
    if not cvv.isdigit() or len(cvv) < 3 or len(cvv) > 4:
        return False, "Invalid CVV"
    
    # Check cardholder name (not empty)
    if not card_holder or len(card_holder.strip()) < 3:
        return False, "Invalid cardholder name"
    
    return True, ""
