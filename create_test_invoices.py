#!/usr/bin/env python3
"""
Quick script to generate test invoice PNG images for local testing.
No external OCR dependencies needed - just creates images with text.
"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_test_invoice(filename: str, quality: str = "high"):
    """Create a test invoice image with readable text."""
    
    # Create image with white background
    width, height = 800, 1000
    img = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(img)
    
    # Try to use a better font, fall back to default
    try:
        title_font = ImageFont.truetype("arial.ttf", 28)
        header_font = ImageFont.truetype("arial.ttf", 20)
        body_font = ImageFont.truetype("arial.ttf", 14)
    except:
        title_font = ImageFont.load_default()
        header_font = ImageFont.load_default()
        body_font = ImageFont.load_default()
    
    # Invoice content
    y_pos = 20
    
    # Title
    draw.text((300, y_pos), "INVOICE", fill='black', font=title_font)
    y_pos += 50
    
    # Separator
    draw.rectangle([(20, y_pos), (780, y_pos+2)], fill='black')
    y_pos += 20
    
    # Header info
    draw.text((20, y_pos), "Invoice#: INV-2024-001234", fill='black', font=header_font)
    y_pos += 35
    draw.text((20, y_pos), "Date: 2024-02-28", fill='black', font=header_font)
    y_pos += 35
    
    # From/To section
    y_pos += 20
    draw.text((20, y_pos), "FROM:", fill='black', font=header_font)
    y_pos += 28
    draw.text((40, y_pos), "ABC Corporation", fill='black', font=body_font)
    y_pos += 20
    draw.text((40, y_pos), "123 Business Street", fill='black', font=body_font)
    y_pos += 20
    draw.text((40, y_pos), "New York, NY 10001", fill='black', font=body_font)
    
    y_pos += 40
    draw.text((20, y_pos), "TO:", fill='black', font=header_font)
    y_pos += 28
    draw.text((40, y_pos), "XYZ Company Inc", fill='black', font=body_font)
    y_pos += 20
    draw.text((40, y_pos), "456 Corporate Ave", fill='black', font=body_font)
    y_pos += 20
    draw.text((40, y_pos), "Los Angeles, CA 90001", fill='black', font=body_font)
    
    # Items table
    y_pos += 50
    draw.rectangle([(20, y_pos), (780, y_pos+2)], fill='black')
    y_pos += 15
    
    draw.text((40, y_pos), "Description", fill='black', font=header_font)
    draw.text((450, y_pos), "Quantity", fill='black', font=header_font)
    draw.text((600, y_pos), "Unit Price", fill='black', font=header_font)
    draw.text((750, y_pos), "Total", fill='black', font=header_font)
    y_pos += 30
    
    draw.rectangle([(20, y_pos), (780, y_pos+2)], fill='gray')
    y_pos += 15
    
    # Item 1
    draw.text((40, y_pos), "Professional Services - Development", fill='black', font=body_font)
    draw.text((450, y_pos), "40", fill='black', font=body_font)
    draw.text((600, y_pos), "$150.00", fill='black', font=body_font)
    draw.text((750, y_pos), "$6,000.00", fill='black', font=body_font)
    y_pos += 30
    
    # Item 2
    draw.text((40, y_pos), "Technical Support - Monthly", fill='black', font=body_font)
    draw.text((450, y_pos), "1", fill='black', font=body_font)
    draw.text((600, y_pos), "$500.00", fill='black', font=body_font)
    draw.text((750, y_pos), "$500.00", fill='black', font=body_font)
    y_pos += 30
    
    # Item 3
    draw.text((40, y_pos), "Infrastructure Setup & Configuration", fill='black', font=body_font)
    draw.text((450, y_pos), "16", fill='black', font=body_font)
    draw.text((600, y_pos), "$125.00", fill='black', font=body_font)
    draw.text((750, y_pos), "$2,000.00", fill='black', font=body_font)
    y_pos += 40
    
    draw.rectangle([(20, y_pos), (780, y_pos+2)], fill='black')
    y_pos += 20
    
    # Totals
    draw.text((550, y_pos), "Subtotal:", fill='black', font=header_font)
    draw.text((750, y_pos), "$8,500.00", fill='black', font=header_font)
    y_pos += 30
    
    draw.text((550, y_pos), "Tax (10%):", fill='black', font=header_font)
    draw.text((750, y_pos), "$850.00", fill='black', font=header_font)
    y_pos += 30
    
    draw.rectangle([(550, y_pos), (780, y_pos+3)], fill='black')
    y_pos += 10
    
    draw.text((550, y_pos), "TOTAL DUE:", fill='black', font=header_font)
    draw.text((750, y_pos), "$9,350.00", fill='black', font=header_font)
    y_pos += 40
    
    # Terms
    draw.text((20, y_pos), "Terms: Net 30 days", fill='black', font=body_font)
    y_pos += 25
    draw.text((20, y_pos), "Payment method: Bank transfer or Credit card", fill='black', font=body_font)
    y_pos += 25
    draw.text((20, y_pos), "Thank you for your business!", fill='black', font=body_font)
    
    # Save
    os.makedirs("test_data", exist_ok=True)
    img.save(f"test_data/{filename}")
    print(f"✅ Created: test_data/{filename}")


if __name__ == "__main__":
    print("Creating test invoice PNG images...")
    print()
    
    create_test_invoice("invoice_high_quality.png", "high")
    create_test_invoice("invoice_medium_quality.png", "medium")
    create_test_invoice("invoice_low_quality.png", "low")
    
    print()
    print("✅ All test invoices created in test_data/")
