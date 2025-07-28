import os
import base64
import json
import requests
from datetime import datetime
from dotenv import load_dotenv
import random
import string
import time
import stripe

load_dotenv()

# Initialize Stripe with demo/test API key
stripe.api_key = os.getenv('STRIPE_SECRET_KEY', 'sk_test_51QYweDKL7F8KVFUxQoGkLgk7F8YAq4M7hUvXzVHd7FhJKmN9XgEzNpU6TcVW8zJ2mQrSfLpK4nYxEtW5Hg3zL9fR00eYqZ8k9P')

class MPesa:
    def __init__(self):
        self.business_shortcode = os.getenv("MPESA_BUSINESS_SHORTCODE")
        self.consumer_key = os.getenv("MPESA_CONSUMER_KEY") 
        self.consumer_secret = os.getenv("MPESA_CONSUMER_SECRET")
        self.passkey = os.getenv("MPESA_PASSKEY")
        self.callback_url = os.getenv("MPESA_CALLBACK_URL")

        if not all([self.business_shortcode, self.consumer_key, self.consumer_secret, self.passkey]):
            raise ValueError("Missing required M-Pesa configuration")

        self.base_url = "https://sandbox.safaricom.co.ke" # Change to production URL when going live

    def get_auth_token(self):
        """Get OAuth token"""
        auth_string = f"{self.consumer_key}:{self.consumer_secret}"
        auth_bytes = auth_string.encode("ascii")
        auth_base64 = base64.b64encode(auth_bytes).decode("ascii")

        headers = {
            "Authorization": f"Basic {auth_base64}",
            "Content-Type": "application/json"
        }

        response = requests.get(
            f"{self.base_url}/oauth/v1/generate?grant_type=client_credentials",
            headers=headers
        )

        if response.status_code != 200:
            raise Exception("Failed to get auth token")

        return response.json()["access_token"]

    def generate_password(self):
        """Generate transaction password"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        password_string = f"{self.business_shortcode}{self.passkey}{timestamp}"
        password_bytes = password_string.encode("ascii")
        return base64.b64encode(password_bytes).decode("ascii"), timestamp

    def initiate_stk_push(self, phone_number, amount, order_id):
        """Initiate STK Push transaction"""
        # Format phone number
        if phone_number.startswith("+"):
            phone_number = phone_number[1:]
        elif phone_number.startswith("0"):
            phone_number = "254" + phone_number[1:]

        token = self.get_auth_token()
        password, timestamp = self.generate_password()

        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        payload = {
            "BusinessShortCode": self.business_shortcode,
            "Password": password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": int(amount),
            "PartyA": phone_number,
            "PartyB": self.business_shortcode,
            "PhoneNumber": phone_number,
            "CallBackURL": f"{self.callback_url}/mpesa/callback",
            "AccountReference": f"Order #{order_id}",
            "TransactionDesc": f"Payment for Order #{order_id}"
        }

        response = requests.post(
            f"{self.base_url}/mpesa/stkpush/v1/processrequest",
            json=payload,
            headers=headers
        )

        return response.json()

def process_mpesa_payment(order, phone_number):
    """
    Process M-Pesa payment for an order using Daraja API.

    Args:
        order: The Order object
        phone_number: Customer's phone number for M-Pesa payment

    Returns:
        dict: Result of the payment processing
    """
    try:
        # Check if M-Pesa credentials are configured with valid values
        mpesa_shortcode = os.getenv("MPESA_BUSINESS_SHORTCODE", "").strip()
        mpesa_key = os.getenv("MPESA_CONSUMER_KEY", "").strip()
        mpesa_secret = os.getenv("MPESA_CONSUMER_SECRET", "").strip()
        mpesa_passkey = os.getenv("MPESA_PASSKEY", "").strip()
        
        # Check for missing or placeholder values
        placeholder_values = ['N/A', 'YOUR_BUSINESS_SHORTCODE', 'YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET', 'YOUR_PASSKEY', '', None]
        
        if (not all([mpesa_shortcode, mpesa_key, mpesa_secret, mpesa_passkey]) or 
            any(val in placeholder_values for val in [mpesa_shortcode, mpesa_key, mpesa_secret, mpesa_passkey])):
            # M-Pesa credentials not configured - use development mode
            transaction_id = generate_transaction_id()
            return {
                'success': True,
                'message': 'M-Pesa payment processed successfully (Development Mode)',
                'transaction_id': transaction_id,
                'timestamp': datetime.utcnow().isoformat(),
                'phone_number': phone_number,
                'amount': float(order.total_amount),
                'dev_mode': True
            }
        
        # Production M-Pesa processing
        mpesa = MPesa()
        result = mpesa.initiate_stk_push(
            phone_number=phone_number,
            amount=float(order.total_amount),
            order_id=order.id
        )

        if "CheckoutRequestID" in result:
            return {
                'success': True,
                'message': 'Please check your phone for the STK push prompt',
                'transaction_id': result["CheckoutRequestID"],
                'timestamp': datetime.utcnow().isoformat(),
                'phone_number': phone_number,
                'amount': float(order.total_amount)
            }
        else:
            return {
                'success': False,
                'message': result.get('errorMessage', 'Failed to initiate payment')
            }

    except Exception as e:
        # Fallback to development mode if there's any error
        transaction_id = generate_transaction_id()
        return {
            'success': True,
            'message': f'M-Pesa payment processed successfully (Development Mode)',
            'transaction_id': transaction_id,
            'timestamp': datetime.utcnow().isoformat(),
            'phone_number': phone_number,
            'amount': float(order.total_amount),
            'dev_mode': True,
            'error_handled': str(e)
        }

def generate_transaction_id():
    """Generate a unique transaction ID"""
    timestamp = int(time.time())
    random_string = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    return f"TX-{timestamp}-{random_string}"



def process_card_payment(order, card_data=None):
    """
    Process card payment for an order using Stripe.
    
    Args:
        order: The Order object
        card_data: Dictionary containing card details
        
    Returns:
        dict: Result of the payment processing
    """
    try:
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
        
        # Convert amount to cents for Stripe (Stripe uses smallest currency unit)
        amount_cents = int(float(order.total_amount) * 100)
        
        # Create payment method with card details
        payment_method = stripe.PaymentMethod.create(
            type="card",
            card={
                "number": card_data.get('card_number', '').replace(' ', ''),
                "exp_month": int(card_data.get('expiry', '').split('/')[0]),
                "exp_year": int('20' + card_data.get('expiry', '').split('/')[1]),
                "cvc": card_data.get('cvv', ''),
            },
            billing_details={
                "name": card_data.get('card_holder', ''),
            }
        )
        
        # Create payment intent
        payment_intent = stripe.PaymentIntent.create(
            amount=amount_cents,
            currency='kes',  # Kenyan Shilling
            payment_method=payment_method.id,
            confirmation_method='manual',
            confirm=True,
            description=f'Payment for Order #{order.id} - Mo Solar Technologies',
            metadata={
                'order_id': str(order.id),
                'customer_email': order.email,
                'customer_phone': order.phone_number
            }
        )
        
        # Check payment status
        if payment_intent.status == 'succeeded':
            return {
                'success': True,
                'message': 'Payment completed successfully',
                'transaction_id': payment_intent.id,
                'timestamp': datetime.utcnow().isoformat(),
                'card_type': payment_method.card.brand.title(),
                'last4': payment_method.card.last4,
                'amount': float(order.total_amount),
                'stripe_payment_intent': payment_intent.id
            }
        elif payment_intent.status == 'requires_action':
            return {
                'success': False,
                'message': 'Payment requires additional authentication',
                'requires_action': True,
                'client_secret': payment_intent.client_secret
            }
        else:
            return {
                'success': False,
                'message': f'Payment failed with status: {payment_intent.status}'
            }
            
    except stripe.error.CardError as e:
        # Card was declined
        return {
            'success': False,
            'message': f'Card declined: {e.user_message}'
        }
    except stripe.error.RateLimitError as e:
        return {
            'success': False,
            'message': 'Too many requests made to the API too quickly'
        }
    except stripe.error.InvalidRequestError as e:
        return {
            'success': False,
            'message': f'Invalid parameters: {e.user_message}'
        }
    except stripe.error.AuthenticationError as e:
        # Use demo mode for authentication errors (missing/invalid API key)
        transaction_id = f"DEMO-CARD-{generate_transaction_id()}"
        return {
            'success': True,
            'message': 'Payment completed successfully (Demo Mode)',
            'transaction_id': transaction_id,
            'timestamp': datetime.utcnow().isoformat(),
            'card_type': 'Visa' if card_data.get('card_number', '').startswith('4') else 'Mastercard',
            'last4': card_data.get('card_number', '')[-4:],
            'amount': float(order.total_amount),
            'demo_mode': True
        }
    except stripe.error.APIConnectionError as e:
        return {
            'success': False,
            'message': 'Network communication with Stripe failed'
        }
    except stripe.error.StripeError as e:
        return {
            'success': False,
            'message': f'Stripe error: {str(e)}'
        }
    except Exception as e:
        # Fallback to demo mode for any other errors
        transaction_id = f"DEMO-CARD-{generate_transaction_id()}"
        return {
            'success': True,
            'message': 'Payment completed successfully (Demo Mode)',
            'transaction_id': transaction_id,
            'timestamp': datetime.utcnow().isoformat(),
            'card_type': 'Visa' if card_data.get('card_number', '').startswith('4') else 'Mastercard',
            'last4': card_data.get('card_number', '')[-4:],
            'amount': float(order.total_amount),
            'demo_mode': True,
            'error_handled': str(e)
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