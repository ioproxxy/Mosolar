#!/usr/bin/env python3
"""
Create default invoice template for Mo Solar Technologies
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app
from models import db, InvoiceTemplate

def create_default_template():
    """Create the default invoice template"""
    with app.app_context():
        # Check if default template already exists
        existing_template = InvoiceTemplate.query.filter_by(
            name='Mo Solar Technologies Standard Invoice'
        ).first()
        
        if existing_template:
            print("Default invoice template already exists!")
            return existing_template
        
        # Create new default template
        default_template = InvoiceTemplate(
            name='Mo Solar Technologies Standard Invoice',
            template_type='invoice',
            company_name='Mo Solar Technologies',
            company_address='P.O. Box 12345, Nairobi 00100, Kenya\nWestlands Business District\nNairobi, Kenya',
            company_phone='+254 700 123 456',
            company_email='info@mo-solar-technologies.co.ke',
            company_logo_url='',
            header_text='Professional Solar Solutions for Kenya - Powering Your Future with Clean Energy',
            footer_text='Thank you for choosing Mo Solar Technologies - We brighten your world one panel at a time!',
            terms_conditions='''Payment is due within 30 days of invoice date. Late payments may incur additional charges of 1.5% per month.

All products come with manufacturer warranty as specified. Installation warranty provided separately for 5 years.

Prices are subject to change without notice. All installations must be performed by certified technicians.

Returns are accepted within 14 days of delivery for unopened items in original packaging.''',
            payment_instructions='''Payments can be made via:

• M-Pesa: Paybill 123456 (Account: Your Invoice Number)
• Airtel Money: Send to +254 700 123 456  
• Bank Transfer: Standard Chartered Bank
  Account: 0102030405
  Branch: Westlands
• Credit/Debit Cards: Online payment available on our website

Please reference your invoice number when making payment.
For payment confirmation, call +254 700 123 456 or email payments@mo-solar-technologies.co.ke''',
            is_active=True
        )
        
        db.session.add(default_template)
        db.session.commit()
        
        print("✓ Default invoice template created successfully!")
        print(f"Template ID: {default_template.id}")
        print(f"Template Name: {default_template.name}")
        print(f"Company: {default_template.company_name}")
        
        return default_template

if __name__ == "__main__":
    create_default_template()