import random
import string
import time
from datetime import datetime

def generate_transaction_id():
    """Generate a unique transaction ID"""
    timestamp = int(time.time())
    random_string = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    return f"TX-{timestamp}-{random_string}"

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
    # Validate phone number (simple Kenya format check)
    if not phone_number.startswith('+254') and not phone_number.startswith('254') and not phone_number.startswith('0'):
        return {
            'success': False,
            'message': 'Invalid phone number format. Please use +254XXXXXXXXX, 254XXXXXXXXX, or 07XXXXXXXX format.'
        }
    
    # Normalize phone number to international format if needed
    if phone_number.startswith('0'):
        phone_number = '+254' + phone_number[1:]
    elif not phone_number.startswith('+'):
        phone_number = '+' + phone_number
    
    # Simulate payment processing delay
    time.sleep(2)
    
    # Generate transaction ID
    transaction_id = f"MPESA-{generate_transaction_id()}"
    
    # Simulate successful payment (in production would call M-Pesa API)
    return {
        'success': True,
        'message': 'Payment completed successfully via M-Pesa',
        'transaction_id': transaction_id,
        'timestamp': datetime.utcnow().isoformat(),
        'phone_number': phone_number,
        'amount': float(order.total_amount)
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
    # Validate phone number (simple Kenya format check)
    if not phone_number.startswith('+254') and not phone_number.startswith('254') and not phone_number.startswith('0'):
        return {
            'success': False,
            'message': 'Invalid phone number format. Please use +254XXXXXXXXX, 254XXXXXXXXX, or 07XXXXXXXX format.'
        }
    
    # Normalize phone number to international format if needed
    if phone_number.startswith('0'):
        phone_number = '+254' + phone_number[1:]
    elif not phone_number.startswith('+'):
        phone_number = '+' + phone_number
    
    # Simulate payment processing delay
    time.sleep(1.5)
    
    # Generate transaction ID
    transaction_id = f"AIRTEL-{generate_transaction_id()}"
    
    # Simulate successful payment (in production would call Airtel Money API)
    return {
        'success': True,
        'message': 'Payment completed successfully via Airtel Money',
        'transaction_id': transaction_id,
        'timestamp': datetime.utcnow().isoformat(),
        'phone_number': phone_number,
        'amount': float(order.total_amount)
    }

def process_card_payment(order, card_data=None):
    """
    Process card payment for an order.
    This is a mock implementation for card payments.
    
    Args:
        order: The Order object
        card_data: Dictionary containing card details
        
    Returns:
        dict: Result of the payment processing
    """
    # Check if we have card data
    if not card_data:
        return {
            'success': False,
            'message': 'Card details are required'
        }
    
    # Validate card details using our validation function
    is_valid, error_message = validate_card_details(
        card_data.get('card_number', ''),
        card_data.get('expiry', ''),
        card_data.get('cvv', ''),
        card_data.get('card_holder', '')
    )
    
    if not is_valid:
        return {
            'success': False,
            'message': error_message
        }
    
    # Simulate payment processing delay
    time.sleep(2)
    
    # Generate transaction ID
    transaction_id = f"CARD-{generate_transaction_id()}"
    
    # Simulate successful payment with mock card processor
    return {
        'success': True,
        'message': 'Payment completed successfully',
        'transaction_id': transaction_id,
        'timestamp': datetime.utcnow().isoformat(),
        'card_type': 'Visa' if card_data.get('card_number', '').startswith('4') else 'Mastercard',
        'amount': float(order.total_amount)
    }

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
    
    # Basic card number validation
    if not card_number.isdigit():
        return False, 'Card number must contain only digits'
    
    if not (13 <= len(card_number) <= 19):
        return False, 'Card number must be between 13 and 19 digits'
    
    # Basic card type check
    if not (card_number.startswith('4') or  # Visa
            card_number.startswith('5') or  # Mastercard
            card_number.startswith('3')):   # Amex
        return False, 'Unsupported card type'
    
    # Expiry date validation
    if not expiry or '/' not in expiry:
        return False, 'Expiry date must be in MM/YY format'
    
    try:
        month, year = expiry.split('/')
        month = int(month)
        year = int('20' + year) if len(year) == 2 else int(year)
        
        current_year = datetime.now().year
        current_month = datetime.now().month
        
        if year < current_year or (year == current_year and month < current_month):
            return False, 'Card has expired'
        
        if not (1 <= month <= 12):
            return False, 'Invalid expiry month'
    except ValueError:
        return False, 'Invalid expiry date format'
    
    # CVV validation
    if not cvv.isdigit():
        return False, 'CVV must contain only digits'
    
    if not (3 <= len(cvv) <= 4):
        return False, 'CVV must be 3 or 4 digits'
    
    # Cardholder name validation
    if not card_holder or len(card_holder.strip()) < 3:
        return False, 'Cardholder name is required'
    
    # Luhn algorithm check (simple card number checksum)
    digits = [int(d) for d in card_number]
    odd_digits = digits[-1::-2]
    even_digits = digits[-2::-2]
    checksum = sum(odd_digits)
    for d in even_digits:
        checksum += sum(divmod(d * 2, 10))
    
    if checksum % 10 != 0:
        return False, 'Invalid card number'
    
    return True, 'Card details validated successfully'
