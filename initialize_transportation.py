#!/usr/bin/env python3

"""
Initialize transportation rates for Mo Solar Technologies
Run this script to populate the database with default transportation rates
"""

from app import app
from transportation_calculator import initialize_transportation_rates

if __name__ == "__main__":
    with app.app_context():
        print("Initializing transportation rates...")
        initialize_transportation_rates()
        print("Transportation rates initialized successfully!")
        print("\nAvailable vehicle types:")
        print("- Motorbike: KSh 200 base + KSh 25/km (max 15kg)")
        print("- Van: KSh 500 base + KSh 45/km (max 500kg)")
        print("- Lorry: KSh 1000 base + KSh 80/km (max 2000kg)")