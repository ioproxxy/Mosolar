#!/usr/bin/env python3
"""
Test PDF generation for Mo Solar Technologies invoices
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app
from models import db, Order, InvoiceTemplate
from pdf_generator import generate_invoice_pdf

def test_pdf_generation():
    """Test the PDF generation with a real order"""
    with app.app_context():
        # Get the first order
        order = Order.query.first()
        if not order:
            print("❌ No orders found in database")
            return
        
        print(f"✓ Found order #{order.id}")
        print(f"  Customer: {order.user.first_name} {order.user.last_name}")
        print(f"  Email: {order.contact_email}")
        print(f"  Total: KES {order.total_amount:,.2f}")
        print(f"  Items: {len(order.items)}")
        
        # Get the default template
        template = InvoiceTemplate.query.filter_by(is_active=True).first()
        if not template:
            print("❌ No invoice template found")
            return
            
        print(f"✓ Using template: {template.name}")
        
        try:
            # Generate PDF
            pdf_buffer = generate_invoice_pdf(order, template)
            
            # Save to file for testing
            filename = f"test_invoice_{order.id:06d}.pdf"
            with open(filename, 'wb') as f:
                f.write(pdf_buffer.getvalue())
            
            print(f"✓ PDF generated successfully!")
            print(f"  File: {filename}")
            print(f"  Size: {len(pdf_buffer.getvalue())} bytes")
            
            return True
            
        except Exception as e:
            print(f"❌ Error generating PDF: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    success = test_pdf_generation()
    if success:
        print("\n🎉 PDF generation test completed successfully!")
    else:
        print("\n💥 PDF generation test failed!")