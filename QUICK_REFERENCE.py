#!/usr/bin/env python3
"""
Quick Reference - Common Testing Commands
Cheat sheet for testing the Agentic Document Extraction System
"""

def print_quick_reference():
    ref = """
╔══════════════════════════════════════════════════════════════════════════════╗
║                        QUICK REFERENCE - TEST COMMANDS                       ║
║                                                                               ║
║                    Agentic Document Extraction System                        ║
╚══════════════════════════════════════════════════════════════════════════════╝


📋 TABLE OF CONTENTS
═══════════════════════════════════════════════════════════════════════════════
  1. Data Generation
  2. Server Operations
  3. Client Operations
  4. Testing All Tools
  5. System Verification
  6. Troubleshooting Commands


‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾

1️⃣  DATA GENERATION
═══════════════════════════════════════════════════════════════════════════════

Generate PNG test images (invoices):
  python create_test_invoices.py

Generate PDF test documents (invoices + ID cards):
  python create_pdf_test_data.py

Generate both:
  python create_test_invoices.py && python create_pdf_test_data.py


2️⃣  SERVER OPERATIONS
═══════════════════════════════════════════════════════════════════════════════

Start server in SOCKET MODE (recommended for external clients):
  python -m agentic_doc_mcp.server --socket

Start server in SOCKET MODE on custom port:
  python -m agentic_doc_mcp.server --socket --port 5556

Start server in STDIO MODE (subprocess mode):
  python -m agentic_doc_mcp.server

List available tools:
  python -m agentic_doc_mcp.server --list-tools


3️⃣  CLIENT OPERATIONS
═══════════════════════════════════════════════════════════════════════════════

OPTION A: Simple CLI Client (Direct Tool Calls)
────────────────────────────────────────────────

With automatic subprocess server:
  python cli_mcp_client.py --file test_data/invoice_high_quality.png \\
                           --schema invoice

With external socket server:
  python cli_mcp_client.py --file test_data/invoice_high_quality.png \\
                           --schema invoice \\
                           --external-server

Save result to JSON:
  python cli_mcp_client.py --file test_data/invoice_high_quality.png \\
                           --schema invoice \\
                           --output result.json


OPTION B: Intelligent Agent Client (Recommended)
──────────────────────────────────────────────────

Terminal 1 (Server):
  python -m agentic_doc_mcp.server --socket

Terminal 2 (Client - Test PNG invoice):
  python intelligent_client.py --file test_data/invoice_high_quality.png \\
                               --schema invoice

Terminal 2 (Client - Test PDF invoice):
  python intelligent_client.py --file test_data/pdf/invoice_sample_1.pdf \\
                               --schema invoice

Terminal 2 (Client - Test ID card):
  python intelligent_client.py --file test_data/pdf/id_card_sample_1.pdf \\
                               --schema id_card

With custom provider:
  python intelligent_client.py --file test_data/invoice_high_quality.png \\
                               --schema invoice \\
                               --provider tesseract

Save result to file:
  python intelligent_client.py --file test_data/invoice_high_quality.png \\
                               --schema invoice \\
                               --output invoice_result.json

Use custom server:
  python intelligent_client.py --file test_data/invoice_high_quality.png \\
                               --schema invoice \\
                               --server-host myhost \\
                               --server-port 5556


4️⃣  TESTING ALL TOOLS
═══════════════════════════════════════════════════════════════════════════════

Test all 9 MCP tools:

Terminal 1 (Server):
  python -m agentic_doc_mcp.server --socket

Terminal 2 (Test runner):
  python test_all_tools.py

This will test:
  ✓ list_schemas()
  ✓ list_providers()
  ✓ list_extraction_tools()
  ✓ get_runtime_config()
  ✓ get_schema(schema_name)
  ✓ classify_document(document_path)
  ✓ analyze_document(document_path)
  ✓ plan_extraction(document_type, quality)
  ✓ extract_document(document_path, schema_name)


5️⃣  SYSTEM VERIFICATION
═══════════════════════════════════════════════════════════════════════════════

Verify test data availability:
  python verify_test_data.py

View comprehensive testing guide:
  python TESTING_GUIDE.py

View this quick reference:
  python QUICK_REFERENCE.py

Check Python environment:
  python -c "import sys; print(f'Python {sys.version}')"

Verify Tesseract installation:
  python -c "import pytesseract; print(pytesseract.get_tesseract_version())"

List installed packages:
  pip list


6️⃣  TROUBLESHOOTING COMMANDS
═══════════════════════════════════════════════════════════════════════════════

Port already in use (5555):
  # Windows - Find process using port
  netstat -ano | findstr :5555
  # Kill process
  taskkill /PID <pid> /F

Check if server is running:
  # Windows - Try to connect
  telnet localhost 5555
  # OR Python
  python -c "import socket; s=socket.socket(); s.connect(('localhost',5555)); print('OK')"

Debug server logs:
  python -m agentic_doc_mcp.server --socket 2>&1 | tee server.log

Reinstall package:
  pip install -e .

Reinstall dependencies:
  pip install -r requirements.txt

Reset Python environment:
  deactivate
  .venv\\Scripts\\activate

Check file paths:
  python -c "from pathlib import Path; print(Path.cwd())"
  dir test_data
  dir test_data\\pdf


═══════════════════════════════════════════════════════════════════════════════

📚 COMMON WORKFLOWS
═══════════════════════════════════════════════════════════════════════════════

WORKFLOW 1: Start Fresh (New Session)
──────────────────────────────────────
1. cd c:\\Sujit Kr\\AI-ML\\Agentic
2. .venv\\Scripts\\activate                              [Optional]
3. python -m agentic_doc_mcp.server --socket         [Terminal 1]
4. python intelligent_client.py --file test_data/invoice_high_quality.png \\
                               --schema invoice    [Terminal 2]


WORKFLOW 2: Develop & Test Extraction Rules
────────────────────────────────────────────
1. Start server: python -m agentic_doc_mcp.server --socket
2. Edit rules: vim rules/invoice.rules.json
3. Save and test: python intelligent_client.py --file test_data/invoice_high_quality.png \\
                                               --schema invoice
4. Check output, adjust rules, repeat


WORKFLOW 3: Test Multiple Documents
─────────────────────────────────────
# PNG images
python intelligent_client.py --file test_data/invoice_high_quality.png --schema invoice
python intelligent_client.py --file test_data/invoice_medium_quality.png --schema invoice
python intelligent_client.py --file test_data/invoice_low_quality.png --schema invoice

# PDF invoices
python intelligent_client.py --file test_data/pdf/invoice_sample_1.pdf --schema invoice
python intelligent_client.py --file test_data/pdf/invoice_sample_2.pdf --schema invoice
python intelligent_client.py --file test_data/pdf/invoice_sample_3.pdf --schema invoice

# ID cards
python intelligent_client.py --file test_data/pdf/id_card_sample_1.pdf --schema id_card
python intelligent_client.py --file test_data/pdf/id_card_sample_2.pdf --schema id_card
python intelligent_client.py --file test_data/pdf/id_card_sample_3.pdf --schema id_card


WORKFLOW 4: Batch Process & Save Results
──────────────────────────────────────────
python intelligent_client.py --file test_data/invoice_high_quality.png \\
                             --schema invoice \\
                             --output result_png_high.json
python intelligent_client.py --file test_data/pdf/invoice_sample_1.pdf \\
                             --schema invoice \\
                             --output result_pdf_sample1.json

# View results
type result_png_high.json
type result_pdf_sample1.json


═══════════════════════════════════════════════════════════════════════════════

🎯 FREQUENTLY NEEDED COMMANDS
═══════════════════════════════════════════════════════════════════════════════

Fastest test (one line):
  python intelligent_client.py --file test_data/invoice_high_quality.png --schema invoice

Fastest with two terminals:
  Terminal 1: python -m agentic_doc_mcp.server --socket
  Terminal 2: python intelligent_client.py --file test_data/invoice_high_quality.png --schema invoice

Test with your own PDF:
  python intelligent_client.py --file /path/to/your.pdf --schema invoice

Save JSON output:
  python intelligent_client.py --file test_data/invoice_high_quality.png --schema invoice --output my_result.json

See server logs:
  python -m agentic_doc_mcp.server --socket 2>&1

Keep test data in sync:
  python verify_test_data.py


═══════════════════════════════════════════════════════════════════════════════

💡 TIPS
═══════════════════════════════════════════════════════════════════════════════

• Use copy-paste: All commands here can be copy-pasted directly
• Multi-line commands: Use \\ to continue on next line in PowerShell
• JSON output: Always use --output flag to save structured results
• Server logs: Open server in separate terminal to see what's happening
• Test with PNGs first: They work better than PDFs for quick testing
• Check verify_test_data.py output: It tells you what's missing


═══════════════════════════════════════════════════════════════════════════════

Need help? Check:
  • COMPREHENSIVE_TESTING_GUIDE.md  - Full documentation
  • TESTING_GUIDE.py                 - View in terminal
  • README.md                        - Project overview
  • Server logs                      - Debug information

═══════════════════════════════════════════════════════════════════════════════

Generated: 2024-01-01
For updates, check: https://github.com/your-repo/agentic-doc-mcp

═══════════════════════════════════════════════════════════════════════════════
"""
    print(ref)


if __name__ == "__main__":
    print_quick_reference()
