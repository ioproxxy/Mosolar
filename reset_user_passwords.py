#!/usr/bin/env python3
"""
Reset all user passwords to match the documented credentials
"""

from main import app, db
from models import User

def reset_passwords():
    """Reset all user passwords to documented values"""
    
    with app.app_context():
        try:
            # Define the correct passwords for each user
            user_passwords = {
                'admin': 'Admin123!',
                'support': 'Support123!',
                'customer': 'Customer123!',
                'installer': 'Installer123!',
                'driver': 'Driver123!',
                'user': 'password123'  # For the additional user
            }
            
            print("Resetting user passwords...")
            updated_count = 0
            
            for username, password in user_passwords.items():
                user = User.query.filter_by(username=username).first()
                if user:
                    user.set_password(password)
                    print(f"✓ Reset password for {username}")
                    updated_count += 1
                else:
                    print(f"✗ User '{username}' not found")
            
            # Commit all changes
            db.session.commit()
            print(f"\n✅ Successfully reset passwords for {updated_count} users")
            print("All users now have their documented passwords!")
            
            # Test the passwords
            print("\n🔍 Testing passwords...")
            for username, password in user_passwords.items():
                user = User.query.filter_by(username=username).first()
                if user:
                    if user.check_password(password):
                        print(f"✓ {username}: Password verification PASSED")
                    else:
                        print(f"✗ {username}: Password verification FAILED")
            
        except Exception as e:
            print(f"Error resetting passwords: {e}")
            db.session.rollback()

if __name__ == "__main__":
    reset_passwords()