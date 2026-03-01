#!/usr/bin/env python3
"""
Test Data Verification and Summary
Shows available test data and verifies system readiness
"""

import os
import json
from pathlib import Path
from datetime import datetime


def get_file_info(file_path):
    """Get file information"""
    if os.path.exists(file_path):
        size = os.path.getsize(file_path)
        size_kb = size / 1024
        return {
            'exists': True,
            'size_bytes': size,
            'size_kb': f"{size_kb:.1f} KB",
            'modified': datetime.fromtimestamp(os.path.getmtime(file_path)).strftime("%Y-%m-%d %H:%M:%S")
        }
    return {'exists': False}


def print_separator(title="", char="=", width=80):
    """Print a separator line"""
    if title:
        pad = (width - len(title) - 2) // 2
        print(f"\n{char * pad} {title} {char * pad}\n")
    else:
        print(f"\n{char * width}\n")


def verify_test_data():
    """Verify all test data files"""
    project_root = Path(__file__).parent
    
    print(f"\n{'='*80}")
    print(f"  TEST DATA VERIFICATION & SYSTEM STATUS")
    print(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*80}")
    
    # PNG Test Data
    print_separator("PNG TEST DATA (IMAGES)")
    png_files = [
        'test_data/invoice_high_quality.png',
        'test_data/invoice_medium_quality.png',
        'test_data/invoice_low_quality.png',
    ]
    
    png_count = 0
    for png_file in png_files:
        full_path = project_root / png_file
        info = get_file_info(full_path)
        status = "✅" if info['exists'] else "❌"
        print(f"{status} {png_file}")
        if info['exists']:
            print(f"   └─ Size: {info['size_kb']}, Modified: {info['modified']}")
            png_count += 1
        else:
            print(f"   └─ NOT FOUND - Run: python create_test_invoices.py")
    
    # PDF Test Data
    print_separator("PDF TEST DATA (INVOICES)")
    invoice_pdfs = [
        'test_data/pdf/invoice_sample_1.pdf',
        'test_data/pdf/invoice_sample_2.pdf',
        'test_data/pdf/invoice_sample_3.pdf',
    ]
    
    pdf_count = 0
    for pdf_file in invoice_pdfs:
        full_path = project_root / pdf_file
        info = get_file_info(full_path)
        status = "✅" if info['exists'] else "❌"
        quality = pdf_file.split('_')[-1].replace('.pdf', '')
        print(f"{status} {pdf_file} ({quality} quality)")
        if info['exists']:
            print(f"   └─ Size: {info['size_kb']}, Modified: {info['modified']}")
            pdf_count += 1
        else:
            print(f"   └─ NOT FOUND - Run: python create_pdf_test_data.py")
    
    print_separator("PDF TEST DATA (ID CARDS)")
    id_pdfs = [
        'test_data/pdf/id_card_sample_1.pdf',
        'test_data/pdf/id_card_sample_2.pdf',
        'test_data/pdf/id_card_sample_3.pdf',
    ]
    
    for pdf_file in id_pdfs:
        full_path = project_root / pdf_file
        info = get_file_info(full_path)
        status = "✅" if info['exists'] else "❌"
        quality = pdf_file.split('_')[-1].replace('.pdf', '')
        print(f"{status} {pdf_file} ({quality} quality)")
        if info['exists']:
            print(f"   └─ Size: {info['size_kb']}, Modified: {info['modified']}")
            pdf_count += 1
        else:
            print(f"   └─ NOT FOUND - Run: python create_pdf_test_data.py")
    
    # Configuration Files
    print_separator("CONFIGURATION & SCHEMA FILES")
    config_files = [
        'config/provider.routing.json',
        'schemas/invoice.schema.json',
        'schemas/id_card.schema.json',
        'rules/invoice.rules.json',
        'rules/id_card.rules.json',
        'pytest.ini',
        'pyproject.toml',
    ]
    
    config_count = 0
    for cfg_file in config_files:
        full_path = project_root / cfg_file
        info = get_file_info(full_path)
        status = "✅" if info['exists'] else "❌"
        print(f"{status} {cfg_file}")
        if info['exists']:
            config_count += 1
    
    # Client Scripts
    print_separator("CLIENT SCRIPTS")
    client_files = [
        'cli_mcp_client.py',
        'intelligent_client.py',
        'test_all_tools.py',
    ]
    
    client_count = 0
    for client_file in client_files:
        full_path = project_root / client_file
        info = get_file_info(full_path)
        status = "✅" if info['exists'] else "❌"
        print(f"{status} {client_file}")
        if info['exists']:
            client_count += 1
    
    # Generator Scripts
    print_separator("DATA GENERATOR SCRIPTS")
    generator_files = [
        'create_test_invoices.py',
        'create_pdf_test_data.py',
    ]
    
    gen_count = 0
    for gen_file in generator_files:
        full_path = project_root / gen_file
        info = get_file_info(full_path)
        status = "✅" if info['exists'] else "❌"
        print(f"{status} {gen_file}")
        if info['exists']:
            gen_count += 1
    
    # Core System
    print_separator("CORE SYSTEM FILES")
    core_files = [
        'src/agentic_doc_mcp/__init__.py',
        'src/agentic_doc_mcp/server.py',
        'src/agentic_doc_mcp/engine.py',
        'src/agentic_doc_mcp/provider_registry.py',
        'src/agentic_doc_mcp/schema_registry.py',
    ]
    
    core_count = 0
    for core_file in core_files:
        full_path = project_root / core_file
        info = get_file_info(full_path)
        status = "✅" if info['exists'] else "❌"
        print(f"{status} {core_file}")
        if info['exists']:
            core_count += 1
    
    # Summary
    print_separator("SUMMARY")
    print(f"📊 Test Data Status:")
    print(f"   PNG Images:        {png_count}/3 available")
    print(f"   PDF Files:         {pdf_count}/6 available")
    print(f"   Config Files:      {config_count}/{len(config_files)} available")
    print(f"   Client Scripts:    {client_count}/{len(client_files)} available")
    print(f"   Generator Scripts: {gen_count}/{len(generator_files)} available")
    print(f"   Core System:       {core_count}/{len(core_files)} available")
    
    total_items = 3 + 6 + len(config_files) + len(client_files) + len(generator_files) + len(core_files)
    total_available = png_count + pdf_count + config_count + client_count + gen_count + core_count
    
    print(f"\n   Total: {total_available}/{total_items} files available")
    
    # Recommendations
    print_separator("RECOMMENDATIONS")
    
    if png_count < 3:
        print("⚠️  PNG test data incomplete")
        print("   Run: python create_test_invoices.py")
    else:
        print("✅ PNG test data complete")
    
    if pdf_count < 6:
        print("⚠️  PDF test data incomplete")
        print("   Run: python create_pdf_test_data.py")
    else:
        print("✅ PDF test data complete")
    
    if client_count == len(client_files):
        print("✅ Client scripts available")
    
    if core_count == len(core_files):
        print("✅ Core system complete")
    
    # Quick Start Commands
    print_separator("QUICK START COMMANDS")
    print("""
1. Generate test data (if not already present):
   python create_test_invoices.py
   python create_pdf_test_data.py

2. Start MCP server (Terminal 1):
   python -m agentic_doc_mcp.server --socket

3. Run intelligent agent (Terminal 2):
   python intelligent_client.py --file test_data/invoice_high_quality.png --schema invoice

4. Test all tools:
   python test_all_tools.py

5. View testing guide:
   python TESTING_GUIDE.py
   or open COMPREHENSIVE_TESTING_GUIDE.md
    """)
    
    print_separator()
    print(f"✅ Verification complete!\n")


if __name__ == "__main__":
    verify_test_data()
