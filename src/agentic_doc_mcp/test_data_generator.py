"""
Test data generator for agentic document extraction.
Creates synthetic OCR scenarios for comprehensive testing.
"""

from agentic_doc_mcp.models import OCRResult, OCRTextBlock


class TestDataGenerator:
    """Generates test scenarios for different document quality levels and types."""

    @staticmethod
    def high_quality_invoice() -> OCRResult:
        """High quality invoice OCR - perfect text recognition."""
        text = """ACME CORPORATION
Invoice Number: INV-2026-003

Invoice Date: 02/27/2026
Due Date: 03/15/2026

FROM:
Vendor: ACME Corporation
Address: 6555 Business Avenue
City: Denver, CO 80202
Phone: (555) 123-4567

BILL TO:
Customer: John Smith
Address: 123 Main Street
City: New York, NY 10001

Items:
Description              Quantity    Unit Price    Amount
Professional Services    40 hours    $150.00       $6,000.00
Software License         1           $500.00       $500.00

Subtotal:                                         $6,500.00
Tax (10%):                                        $650.00

Total Due: $7,150.00
Currency: USD

Payment Terms: Net 30
"""
        # Simulate high confidence blocks
        blocks = [
            OCRTextBlock(text="ACME", confidence=0.98),
            OCRTextBlock(text="Invoice", confidence=0.99),
            OCRTextBlock(text="INV-2026-003", confidence=0.99),
            OCRTextBlock(text="02/27/2026", confidence=0.97),
            OCRTextBlock(text="ACME Corporation", confidence=0.98),
            OCRTextBlock(text="John Smith", confidence=0.96),
            OCRTextBlock(text="$7,150.00", confidence=0.99),
            OCRTextBlock(text="USD", confidence=0.99),
        ]
        return OCRResult(full_text=text, blocks=blocks)

    @staticmethod
    def medium_quality_invoice() -> OCRResult:
        """Medium quality invoice - some recognition errors."""
        text = """ACME CORPORATIN
Invioce Nummber INV-2026-004

Invioce Date: 02/27/2026
Due Pate: 03/15/2026

FROM
Vendor ACME Corporatin
Address 6555 Business Ave
City Denver CO 80202

BILL TO
Custumer John Smyth
Address 123 Main Street
City New York NY 10001

Items
Description              Qty    Unit Price    Amount
Profesional Services     40h    $150.00       $6,000.00
Software Licence         1      $500.00       $500.00

Subtotal:                                     $6,500.00
Tax (10%):                                    $650.00

Total Due $7,150.00
Currency USD
"""
        # Simulate medium confidence blocks
        blocks = [
            OCRTextBlock(text="ACME", confidence=0.85),
            OCRTextBlock(text="Invoice", confidence=0.82),
            OCRTextBlock(text="INV-2026-004", confidence=0.88),
            OCRTextBlock(text="02/27/2026", confidence=0.80),
            OCRTextBlock(text="ACME", confidence=0.85),
            OCRTextBlock(text="John Smith", confidence=0.78),
            OCRTextBlock(text="$7,150.00", confidence=0.82),
            OCRTextBlock(text="USD", confidence=0.90),
        ]
        return OCRResult(full_text=text, blocks=blocks)

    @staticmethod
    def low_quality_invoice() -> OCRResult:
        """Low quality invoice - significant OCR errors."""
        text = """4CME C0RP0R4T10N
1nvo1ce 1\/\~0 1NV-2026-005

1nv01ce D4t3 02/27/2026
Due 0473 03/15/2026

FR0M
V3nd0r 4CM3 C0rp
4dr 6555 8us1n3ss
C1ty D3nv3r C0 80202

81LL T0
Cust 50n 5m1th
4dr 123 M41n
C1ty NY NY 10001

1t3ms
D35cr1pt10n         Qt¥    Pr1c3      4m0unt
Pr0f3ss10n4l        40h    $150       $6,000
50ftw4r3           1      $500       $500

5ubt0t4l                              $6,500
T4x                                   $650

T0t4l $7,150
Curr3nc¥ U5D
"""
        # Simulate low confidence blocks
        blocks = [
            OCRTextBlock(text="ACME", confidence=0.55),
            OCRTextBlock(text="Invoice", confidence=0.52),
            OCRTextBlock(text="INV-2026-005", confidence=0.60),
            OCRTextBlock(text="02/27/2026", confidence=0.50),
            OCRTextBlock(text="ACME", confidence=0.55),
            OCRTextBlock(text="Smith", confidence=0.58),
            OCRTextBlock(text="$7,150", confidence=0.62),
            OCRTextBlock(text="USD", confidence=0.65),
        ]
        return OCRResult(full_text=text, blocks=blocks)

    @staticmethod
    def invoice_missing_fields() -> OCRResult:
        """Invoice with missing required fields."""
        text = """ACME CORPORATION
Invoice Number: INV-2026-006

FROM:
Address: 6555 Business Avenue
City: Denver, CO 80202

BILL TO:
Customer: John Smith

Items:
Description              Quantity    Unit Price    Amount
Professional Services    40 hours    $150.00       $6,000.00

Total Amount: $6,000.00
"""
        blocks = [
            OCRTextBlock(text="ACME", confidence=0.95),
            OCRTextBlock(text="INV-2026-006", confidence=0.96),
            OCRTextBlock(text="$6,000.00", confidence=0.95),
        ]
        return OCRResult(full_text=text, blocks=blocks)

    @staticmethod
    def id_card_document() -> OCRResult:
        """ID Card document for classification testing."""
        text = """DRIVER'S LICENSE

ID Number: DL-2026-789456
Date of Birth: 05/15/1990
Issue Date: 01/15/2024
Expiration Date: 01/15/2029

Name: Sarah Johnson
Address: 789 Oak Street, Springfield, IL 62701

Height: 5'6"
Eye Color: Brown
Hair Color: Black

Sex: Female
Class: C

Restrictions: None
"""
        blocks = [
            OCRTextBlock(text="DRIVER'S LICENSE", confidence=0.98),
            OCRTextBlock(text="DL-2026-789456", confidence=0.97),
            OCRTextBlock(text="05/15/1990", confidence=0.96),
            OCRTextBlock(text="Sarah Johnson", confidence=0.95),
        ]
        return OCRResult(full_text=text, blocks=blocks)

    @staticmethod
    def generic_document() -> OCRResult:
        """Generic document for unknown type classification."""
        text = """GENERAL REPORT

Date: February 27, 2026
Subject: Monthly Performance Review

Summary:
This document outlines the key metrics and achievements for the month.

Key Metrics:
- Sales: $250,000
- Customers: 150
- Retention Rate: 92%

Recommendations:
1. Increase marketing spend
2. Focus on customer retention
3. Launch new product line

Prepared by: Management Team
"""
        blocks = [
            OCRTextBlock(text="GENERAL REPORT", confidence=0.94),
            OCRTextBlock(text="February 27, 2026", confidence=0.93),
        ]
        return OCRResult(full_text=text, blocks=blocks)

    @staticmethod
    def invoice_with_special_chars() -> OCRResult:
        """Invoice with special characters and formatting."""
        text = """★══════════════════════════════════════★
           ACME CORPORATION
★══════════════════════════════════════★

Invoice #: INV-2026-007-α
Date: 02/27/2026 | Due: 03/15/2026

┌─ VENDOR ─────────────────────────┐
│ ACME Corporation Ltd.
│ 6555 Business Ave, Denver CO
│ ✉ info@acme.com | ☎ 555-1234
└───────────────────────────────────┘

┌─ CUSTOMER ────────────────────────┐
│ John Smith & Associates
│ 123 Main Street, New York NY
│ ✉ john@email.com
└───────────────────────────────────┘

┌─ ITEMS ───────────────────────────┐
│ Service A (50h @ $100)    $5,000
│ Service B (20h @ $150)    $3,000
│ License (1x) $500         $500
└───────────────────────────────────┘

Subtotal:          $8,500.00
Tax (10%):         $850.00
─────────────────────────────────
TOTAL DUE:        $9,350.00 USD
"""
        blocks = [
            OCRTextBlock(text="ACME", confidence=0.92),
            OCRTextBlock(text="INV-2026-007", confidence=0.89),
            OCRTextBlock(text="$9,350.00", confidence=0.91),
            OCRTextBlock(text="USD", confidence=0.95),
        ]
        return OCRResult(full_text=text, blocks=blocks)

    @staticmethod
    def invoice_handwritten_style() -> OCRResult:
        """Handwritten-style invoice (challenging for OCR)."""
        text = """INWOICE

Inwoice #: 1NV-2026-008
Date: 02/27/26

From:
Acme Comapny
555 Bussiness Blvd
Denver

To:
Johm Smyth
123 Main
New York

What we did:
- Stuff - $5000
- Other stuff - $2000

Total: $7000
Currency: $
"""
        blocks = [
            OCRTextBlock(text="INVOICE", confidence=0.65),
            OCRTextBlock(text="INV", confidence=0.70),
            OCRTextBlock(text="Acme", confidence=0.68),
            OCRTextBlock(text="$7000", confidence=0.72),
        ]
        return OCRResult(full_text=text, blocks=blocks)

    @staticmethod
    def invoice_with_table_format() -> OCRResult:
        """Invoice with complex table formatting."""
        text = """ACME CORPORATION INVOICE

Invoice #: INV-2026-009 | Date: 02/27/2026 | Due: 03/15/2026

Billing Details:
Company: ACME Corporation | Contact: sales@acme.com
Address: 6555 Business Ave, Denver, CO 80202

Customer Details:
Company: Smith Industries | Contact: john@smith.com
Address: 123 Main St, New York, NY 10001

Line Item Details:
┌──┬─────────────────────┬────────┬────────┬──────────┐
│# │ Description         │ Qty    │ Price  │ Amount   │
├──┼─────────────────────┼────────┼────────┼──────────┤
│1 │ Consulting Hours    │ 100    │ $85    │ $8,500   │
│2 │ Software License    │ 2      │ $500   │ $1,000   │
│3 │ Support & Training  │ 40     │ $75    │ $3,000   │
└──┴─────────────────────┴────────┴────────┴──────────┘

Calculation:
  Subtotal:           $12,500.00
  Tax Rate:           10%
  Tax Amount:         $1,250.00
  ─────────────────────────────
  Total Due:          $13,750.00

Payment Terms: Net 30 days
Currency: USD
"""
        blocks = [
            OCRTextBlock(text="INV-2026-009", confidence=0.94),
            OCRTextBlock(text="ACME", confidence=0.96),
            OCRTextBlock(text="$13,750.00", confidence=0.95),
            OCRTextBlock(text="USD", confidence=0.97),
        ]
        return OCRResult(full_text=text, blocks=blocks)


class TestScenarios:
    """Predefined test scenarios with descriptions."""

    SCENARIOS = {
        "high_quality": {
            "name": "High Quality Invoice",
            "description": "Perfect OCR recognition (95%+ confidence)",
            "generator": TestDataGenerator.high_quality_invoice,
            "expected_success_rate": 1.0,
            "expected_strategy": "regex_extraction",
        },
        "medium_quality": {
            "name": "Medium Quality Invoice",
            "description": "Some OCR errors but mostly readable (75-85% confidence)",
            "generator": TestDataGenerator.medium_quality_invoice,
            "expected_success_rate": 0.9,
            "expected_strategy": "regex_extraction with fallbacks",
        },
        "low_quality": {
            "name": "Low Quality Invoice",
            "description": "Significant OCR errors (<70% confidence)",
            "generator": TestDataGenerator.low_quality_invoice,
            "expected_success_rate": 0.5,
            "expected_strategy": "manual_review recommended",
        },
        "missing_fields": {
            "name": "Invoice with Missing Fields",
            "description": "Valid document but required fields not present",
            "generator": TestDataGenerator.invoice_missing_fields,
            "expected_success_rate": 0.4,
            "expected_strategy": "validate and suggest",
        },
        "id_card": {
            "name": "ID Card Document",
            "description": "Tests document type classification",
            "generator": TestDataGenerator.id_card_document,
            "expected_success_rate": None,
            "expected_strategy": "classification test",
        },
        "generic": {
            "name": "Generic Document",
            "description": "Tests unknown document type handling",
            "generator": TestDataGenerator.generic_document,
            "expected_success_rate": None,
            "expected_strategy": "classification test",
        },
        "special_chars": {
            "name": "Invoice with Special Characters",
            "description": "Tests handling of Unicode and special formatting",
            "generator": TestDataGenerator.invoice_with_special_chars,
            "expected_success_rate": 0.85,
            "expected_strategy": "regex with pattern tolerance",
        },
        "handwritten_style": {
            "name": "Handwritten-Style Invoice",
            "description": "Challenging OCR with spelling errors and informal format",
            "generator": TestDataGenerator.invoice_handwritten_style,
            "expected_success_rate": 0.6,
            "expected_strategy": "fallback patterns required",
        },
        "table_format": {
            "name": "Invoice with Table",
            "description": "Complex table formatting with multiple fields",
            "generator": TestDataGenerator.invoice_with_table_format,
            "expected_success_rate": 0.95,
            "expected_strategy": "structured extraction",
        },
    }

    @classmethod
    def get_scenario(cls, name: str) -> dict | None:
        """Get a specific test scenario."""
        return cls.SCENARIOS.get(name)

    @classmethod
    def list_scenarios(cls) -> list[str]:
        """List all available scenario names."""
        return list(cls.SCENARIOS.keys())

    @classmethod
    def get_all_scenarios(cls) -> dict:
        """Get all scenarios."""
        return cls.SCENARIOS.copy()


# Export for easy access
__all__ = ["TestDataGenerator", "TestScenarios"]
