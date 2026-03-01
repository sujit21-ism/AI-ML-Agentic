#!/usr/bin/env python3
"""
Generate sample PDF test documents for invoice and ID card extraction.
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import os
from datetime import datetime, timedelta

def create_invoice_pdf(filename: str, quality: str = "high"):
    """Create a sample invoice PDF."""
    
    # Create PDF document
    doc = SimpleDocTemplate(filename, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
    elements = []
    styles = getSampleStyleSheet()
    
    # Title style
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#333333'),
        spaceAfter=10,
        fontName='Helvetica-Bold'
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        leading=12,
    )
    
    # Title
    elements.append(Paragraph("INVOICE", title_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Invoice details
    invoice_date = datetime.now()
    due_date = invoice_date + timedelta(days=30)
    
    details_data = [
        ["Invoice #:", "INV-2026-001456", "Date:", invoice_date.strftime("%Y-%m-%d")],
        ["Due Date:", due_date.strftime("%Y-%m-%d"), "P.O. Number:", "PO-2026-789"],
    ]
    
    details_table = Table(details_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
    details_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    elements.append(details_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # From/To section
    elements.append(Paragraph("FROM:", heading_style))
    from_data = [
        ["ABC Corporation Inc.", "BILL TO:"],
        ["123 Business Street", "XYZ Company Limited"],
        ["New York, NY 10001", "456 Corporate Avenue"],
        ["USA", "Los Angeles, CA 90001"],
        ["Phone: (555) 123-4567", "USA"],
        ["Email: info@abccorp.com", ""],
    ]
    
    from_table = Table(from_data, colWidths=[3*inch, 3*inch])
    from_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    elements.append(from_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Items table
    elements.append(Paragraph("LINE ITEMS:", heading_style))
    
    items_data = [
        ["Description", "Qty", "Unit Price", "Amount"],
        ["Professional Services - Software Development", "40 hrs", "$150.00", "$6,000.00"],
        ["Technical Support & Consulting - Monthly", "1", "$500.00", "$500.00"],
        ["Infrastructure Setup & Cloud Configuration", "16 hrs", "$125.00", "$2,000.00"],
        ["API Integration & Testing", "8 hrs", "$135.00", "$1,080.00"],
    ]
    
    items_table = Table(items_data, colWidths=[3*inch, 1*inch, 1.5*inch, 1.5*inch])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#cccccc')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
        ('ALIGN', (0, 1), (0, -1), 'LEFT'),
    ]))
    elements.append(items_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Totals
    totals_data = [
        ["", "", "Subtotal:", "$9,580.00"],
        ["", "", "Tax (10%):", "$958.00"],
        ["", "", "TOTAL DUE:", "$10,538.00"],
    ]
    
    totals_table = Table(totals_data, colWidths=[3*inch, 1*inch, 1.5*inch, 1.5*inch])
    totals_table.setStyle(TableStyle([
        ('ALIGN', (2, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (2, 2), (-1, 2), 'Helvetica-Bold'),
        ('FONTSIZE', (2, 2), (-1, 2), 12),
        ('BACKGROUND', (2, 2), (-1, 2), colors.HexColor('#ffcccc')),
        ('GRID', (2, 0), (-1, -1), 0.5, colors.grey),
    ]))
    elements.append(totals_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Terms
    elements.append(Paragraph("TERMS & CONDITIONS:", heading_style))
    terms_text = "Payment Terms: Net 30 days | Late Payment Fee: 1.5% per month | Currency: USD"
    elements.append(Paragraph(terms_text, normal_style))
    elements.append(Spacer(1, 0.2*inch))
    
    elements.append(Paragraph("Thank you for your business!", normal_style))
    
    # Build PDF
    doc.build(elements)
    print(f"✅ Created: {filename}")


def create_id_card_pdf(filename: str, quality: str = "high"):
    """Create a sample ID card verification PDF."""
    
    doc = SimpleDocTemplate(filename, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
    elements = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=20,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=11,
        textColor=colors.HexColor('#333333'),
        spaceAfter=8,
        fontName='Helvetica-Bold'
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=9,
        leading=11,
    )
    
    # Title
    elements.append(Paragraph("GOVERNMENT ISSUED IDENTIFICATION", title_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # ID Details
    id_data = [
        ["Document Type:", "Driver's License", "Issue Date:", "2020-03-15"],
        ["License Number:", "DL-2024-789456", "Expiration Date:", "2028-03-15"],
        ["State/Province:", "New York", "Country:", "United States"],
    ]
    
    id_table = Table(id_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
    id_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('BACKGROUND', (2, 0), (2, -1), colors.lightgrey),
    ]))
    elements.append(id_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Personal Information
    elements.append(Paragraph("HOLDER INFORMATION:", heading_style))
    personal_data = [
        ["Full Name:", "JOHN ALEXANDER SMITH"],
        ["Date of Birth:", "1985-06-22"],
        ["Address:", "1234 Main Street, New York, NY 10001"],
        ["Height:", "5'10\"", "Eye Color:", "Blue"],
        ["Gender:", "Male", "Class:", "D"],
    ]
    
    personal_table = Table(personal_data, colWidths=[1.5*inch, 2.5*inch, 1.5*inch, 1.5*inch])
    personal_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('BACKGROUND', (2, 0), (2, -1), colors.lightgrey),
    ]))
    elements.append(personal_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Restrictions/Endorsements
    elements.append(Paragraph("RESTRICTIONS & ENDORSEMENTS:", heading_style))
    restrictions = [
        ["Restrictions:", "None"],
        ["Endorsements:", "Automatic Transmission"],
        ["Medical Conditions:", "Corrective Lenses Required"],
    ]
    
    restrictions_table = Table(restrictions, colWidths=[1.5*inch, 4.5*inch])
    restrictions_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
    ]))
    elements.append(restrictions_table)
    elements.append(Spacer(1, 0.2*inch))
    
    elements.append(Paragraph("Signature on file | Document verified", normal_style))
    
    # Build PDF
    doc.build(elements)
    print(f"✅ Created: {filename}")


if __name__ == "__main__":
    print("=" * 80)
    print("📄 GENERATING SAMPLE PDF TEST DATA")
    print("=" * 80)
    print()
    
    # Create test_data directory
    os.makedirs("test_data/pdf", exist_ok=True)
    
    print("Creating Invoice PDFs...")
    create_invoice_pdf("test_data/pdf/invoice_sample_1.pdf", quality="high")
    create_invoice_pdf("test_data/pdf/invoice_sample_2.pdf", quality="medium")
    create_invoice_pdf("test_data/pdf/invoice_sample_3.pdf", quality="low")
    
    print("\nCreating ID Card PDFs...")
    create_id_card_pdf("test_data/pdf/id_card_sample_1.pdf", quality="high")
    create_id_card_pdf("test_data/pdf/id_card_sample_2.pdf", quality="medium")
    create_id_card_pdf("test_data/pdf/id_card_sample_3.pdf", quality="low")
    
    print()
    print("=" * 80)
    print("✅ Sample PDF test data created successfully!")
    print("=" * 80)
    print()
    print("📁 PDF Files created:")
    print("  - test_data/pdf/invoice_sample_1.pdf (high quality)")
    print("  - test_data/pdf/invoice_sample_2.pdf (medium quality)")
    print("  - test_data/pdf/invoice_sample_3.pdf (low quality)")
    print("  - test_data/pdf/id_card_sample_1.pdf (high quality)")
    print("  - test_data/pdf/id_card_sample_2.pdf (medium quality)")
    print("  - test_data/pdf/id_card_sample_3.pdf (low quality)")
    print()
    print("🧪 Test with intelligent client:")
    print("  python intelligent_client.py --file test_data/pdf/invoice_sample_1.pdf --schema invoice")
    print("  python intelligent_client.py --file test_data/pdf/id_card_sample_1.pdf --schema id_card")
