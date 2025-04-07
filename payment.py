import random
import string
import re
from datetime import datetime
import os
import logging

# Set up logging
logger = logging.getLogger(__name__)

def generate_transaction_id():
    """Generate a unique transaction ID"""
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    return f"MOS-{timestamp}-{random_str}"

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
    
    # Validate phone number (simple Kenya phone number validation)
    if not phone_number.startswith('+254') and not phone_number.startswith('254') and not phone_number.startswith('07'):
        return {
            'success': False,
            'message': 'Invalid phone number format. Please use a valid Kenyan phone number.'
        }
    
    # If we have a Daraja API key, we would use it here
    # For now, we're just simulating a successful payment
    transaction_id = generate_transaction_id()
    
    # Simulate a successful payment response
    return {
        'success': True,
        'message': 'Payment successful',
        'transaction_id': transaction_id,
        'amount': float(order.total_amount),
        'phone_number': phone_number,
        'timestamp': datetime.now().isoformat()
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
    
    # Validate phone number (simple Kenya phone number validation)
    if not phone_number.startswith('+254') and not phone_number.startswith('254') and not phone_number.startswith('07'):
        return {
            'success': False,
            'message': 'Invalid phone number format. Please use a valid Kenyan phone number.'
        }
    
    # For now, we're just simulating a successful payment
    transaction_id = generate_transaction_id()
    
    # Simulate a successful payment response
    return {
        'success': True,
        'message': 'Payment successful',
        'transaction_id': transaction_id,
        'amount': float(order.total_amount),
        'phone_number': phone_number,
        'timestamp': datetime.now().isoformat()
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
    
    # Check if we have a Stripe API key
    stripe_key = os.environ.get('STRIPE_SECRET_KEY')
    
    if stripe_key:
        # Use Stripe for payment processing
        try:
            import stripe
            stripe.api_key = stripe_key
            
            # Create a payment intent
            intent = stripe.PaymentIntent.create(
                amount=int(float(order.total_amount) * 100),  # Amount in cents
                currency='kes',
                payment_method_types=['card'],
                description=f'Order #{order.id} - MoSolar Technologies',
                metadata={'order_id': order.id}
            )
            
            # In a real implementation, we would use Stripe's client-side SDK to confirm the payment
            # For this demo, we'll simulate a successful payment
            
            return {
                'success': True,
                'message': 'Payment successful',
                'transaction_id': intent.id,
                'amount': float(order.total_amount),
                'timestamp': datetime.now().isoformat()
            }
            
        except ImportError:
            logger.error("Stripe module not found, falling back to mock implementation")
        except Exception as e:
            logger.error(f"Error processing Stripe payment: {e}")
            return {
                'success': False,
                'message': f'Payment processing error: {str(e)}'
            }
    
    # If no Stripe key or there was an error, fall back to mock implementation
    transaction_id = generate_transaction_id()
    
    # Simulate card validation and payment
    if card_data:
        card_number = card_data.get('card_number', '').replace(' ', '')
        expiry = card_data.get('card_expiry', '')
        cvv = card_data.get('card_cvv', '')
        card_holder = card_data.get('card_holder', '')
        
        is_valid, error = validate_card_details(card_number, expiry, cvv, card_holder)
        
        if not is_valid:
            return {
                'success': False,
                'message': f'Invalid card details: {error}'
            }
    
    # Simulate a successful payment
    return {
        'success': True,
        'message': 'Payment successful',
        'transaction_id': transaction_id,
        'amount': float(order.total_amount),
        'timestamp': datetime.now().isoformat()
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
    
    # Check card number (simple check)
    if not card_number.isdigit():
        return False, "Card number should contain only digits"
    
    if len(card_number) < 13 or len(card_number) > 19:
        return False, "Card number should be between 13 and 19 digits"
    
    # Check expiry date format (MM/YY)
    if not re.match(r'^\d{2}/\d{2}$', expiry):
        return False, "Expiry date should be in MM/YY format"
    
    # Parse expiry
    try:
        month, year = expiry.split('/')
        month = int(month)
        year = int('20' + year)  # Convert to 4-digit year
        
        # Check if the card is expired
        now = datetime.now()
        current_year = now.year
        current_month = now.month
        
        if year < current_year or (year == current_year and month < current_month):
            return False, "Card has expired"
        
        # Check if month is valid
        if month < 1 or month > 12:
            return False, "Invalid month in expiry date"
            
    except Exception:
        return False, "Invalid expiry date format"
    
    # Check CVV
    if not cvv.isdigit():
        return False, "CVV should contain only digits"
    
    if len(cvv) < 3 or len(cvv) > 4:
        return False, "CVV should be 3 or 4 digits"
    
    # Check cardholder name
    if not card_holder or len(card_holder.strip()) < 3:
        return False, "Card holder name is required"
    
    return True, ""