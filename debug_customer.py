#!/usr/bin/env python3
"""
Debug script to test customer dashboard functionality
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import app, db
from models import User, Order, Review

def test_customer_dashboard():
    """Test customer dashboard functionality"""
    with app.app_context():
        try:
            # Get customer user
            customer = User.query.filter_by(username='customer').first()
            if not customer:
                print("❌ Customer user not found")
                return False
            
            print(f"✅ Found customer: {customer.username} (ID: {customer.id})")
            
            # Test Order query
            print("Testing Order query...")
            customer_orders = Order.query.filter(Order.user_id == customer.id).order_by(Order.created_at.desc()).all()
            print(f"✅ Found {len(customer_orders)} orders for customer")
            
            # Test Review query  
            print("Testing Review query...")
            customer_reviews = Review.query.filter(Review.user_id == customer.id).all()
            print(f"✅ Found {len(customer_reviews)} reviews for customer")
            
            # Test total calculation
            print("Testing total calculation...")
            total_spent = sum(order.total_amount for order in customer_orders) if customer_orders else 0
            print(f"✅ Total spent: KSh {total_spent:,.2f}")
            
            # Test is_customer method
            print("Testing is_customer method...")
            is_customer = customer.is_customer()
            print(f"✅ is_customer(): {is_customer}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    success = test_customer_dashboard()
    if success:
        print("\n🎉 All customer dashboard tests passed!")
    else:
        print("\n💥 Customer dashboard tests failed!")