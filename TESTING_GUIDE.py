#!/usr/bin/env python3
"""
Comprehensive Testing Guide for Agentic Document Extraction System

This guide documents how to test all features with multiple document types.
"""

def print_guide():
    guide = """
╔══════════════════════════════════════════════════════════════════════════════╗
║                    AGENTIC DOCUMENT EXTRACTION SYSTEM                        ║
║                   COMPREHENSIVE TESTING GUIDE                                ║
╚══════════════════════════════════════════════════════════════════════════════╝

📚 TABLE OF CONTENTS
═══════════════════════════════════════════════════════════════════════════════

1. SYSTEM OVERVIEW
2. AVAILABLE TEST DATA
3. QUICK START GUIDE
4. RUNNING DIFFERENT CLIENTS
5. TESTING ALL TOOLS
6. TESTING INTELLIGENT AGENT
7. TESTING WITH DIFFERENT DOCUMENT TYPES
8. TROUBLESHOOTING


1. SYSTEM OVERVIEW
═══════════════════════════════════════════════════════════════════════════════

The system consists of three main components:

┌─────────────────┐
│  MCP Server     │  - Runs tools (extract, analyze, classify, plan)
│  (FastMCP)      │  - Supports two modes: stdio (subprocess) and socket
└────────┬────────┘
         │
    ┌────┴────────────────────────────────────────┐
    │                                              │
┌───▼──────────┐                          ┌──────▼──────┐
│   CLI Client │  - Direct tool calls    │ Intelligent │
│   (simple)   │    manually specified   │  Agent CLI  │
└──────────────┘                          └─────────────┘
                                          - Auto-orchestrates tools
                                          - Analyzes documents
                                          - Plans strategies
                                          - Returns structured JSON


2. AVAILABLE TEST DATA
═══════════════════════════════════════════════════════════════════════════════

📄 IMAGE TEST DATA (PNG):
  ├─ test_data/invoice_high_quality.png
  ├─ test_data/invoice_medium_quality.png
  └─ test_data/invoice_low_quality.png

📕 PDF TEST DATA:
  ├─ test_data/pdf/invoice_sample_1.pdf (high quality)
  ├─ test_data/pdf/invoice_sample_2.pdf (medium quality)
  ├─ test_data/pdf/invoice_sample_3.pdf (low quality)
  ├─ test_data/pdf/id_card_sample_1.pdf (high quality)
  ├─ test_data/pdf/id_card_sample_2.pdf (medium quality)
  └─ test_data/pdf/id_card_sample_3.pdf (low quality)

Generated with:
  python create_pdf_test_data.py


3. QUICK START GUIDE
═══════════════════════════════════════════════════════════════════════════════

Option A: SIMPLEST WAY (Default Subprocess Mode)
────────────────────────────────────────────────
This is easiest - just run in one terminal:

  python cli_mcp_client.py --file test_data/invoice_high_quality.png --schema invoice

✅ Server spawns automatically, all logs shown in one terminal
❌ Cannot see separate client/server communication


Option B: INTELLIGENT AGENT (Recommended)
──────────────────────────────────────────
Terminal 1 (start server):
  python -m agentic_doc_mcp.server --socket

Terminal 2 (run intelligent client):
  python intelligent_client.py --file test_data/invoice_high_quality.png --schema invoice

✅ Agent automatically:
   - Analyzes document quality
   - Classifies document type
   - Plans extraction strategy
   - Executes extraction with strategy
   - Returns JSON result

✅ See server and client logs separately


4. RUNNING DIFFERENT CLIENTS
═══════════════════════════════════════════════════════════════════════════════

A. Simple CLI Client (Direct Tool Calls)
─────────────────────────────────────────

Mode 1: Default (Spawns subprocess server)
  python cli_mcp_client.py --file test_data/invoice_high_quality.png --schema invoice

Mode 2: Embedded Mode (No server)
  python cli_mcp_client.py --file test_data/invoice_high_quality.png --schema invoice --embed

Mode 3: External Server
  Terminal 1: python -m agentic_doc_mcp.server --socket
  Terminal 2: python cli_mcp_client.py --file test_data/invoice_high_quality.png --schema invoice --external-server


B. Intelligent Agent Client (Auto-Orchestrates Tools)
──────────────────────────────────────────────────────

Terminal 1: python -m agentic_doc_mcp.server --socket
Terminal 2: python intelligent_client.py --file test_data/invoice_high_quality.png --schema invoice

Can also specify:
  --provider tesseract           # (default)
  --server-host localhost         # (default)
  --server-port 5555              # (default)
  --output results.json           # Save to file


5. TESTING ALL TOOLS
═══════════════════════════════════════════════════════════════════════════════

Terminal 1: python -m agentic_doc_mcp.server --socket

Terminal 2: python test_all_tools.py

This tests all 9 available tools:
  ✔ list_schemas           - List available document schemas
  ✔ list_providers         - List OCR providers
  ✔ list_extraction_tools  - List available extraction tools
  ✔ get_runtime_config     - Get server runtime config
  ✔ get_schema             - Get specific schema definition
  ✔ classify_document      - Auto-detect document type
  ✔ analyze_document       - Analyze OCR quality
  ✔ plan_extraction        - Plan extraction strategy
  ✔ extract_document       - Extract fields from document


6. TESTING INTELLIGENT AGENT
═══════════════════════════════════════════════════════════════════════════════

The intelligent agent automatically executes 5 steps:

  STEP 1: Perform OCR
    └─ extract_document(basic extraction)

  STEP 2: Analyze Document Quality
    └─ analyze_document()
    └─ Determines: "low", "medium", or "high"

  STEP 3: Classify Document Type
    └─ classify_document()
    └─ Determines: "invoice", "id_card", etc.

  STEP 4: Plan Extraction Strategy
    └─ plan_extraction(document_type, quality)
    └─ Determines: strategy, fallbacks, thresholds

  STEP 5: Execute Intelligent Extraction
    └─ extract_document(use_agent=True, return_trace=True)
    └─ Returns: structured JSON with reasoning

Flow Visualization:

  INPUT: document.pdf
    │
    ├─ Step 1: OCR ──→ raw_text
    │
    ├─ Step 2: Analyze ──→ quality_rating = "medium"
    │
    ├─ Step 3: Classify ──→ doc_type = "invoice"
    │
    ├─ Step 4: Plan ──→ strategy = "regex_extraction"
    │          │           fallbacks = ["pattern_alternatives", "contextual"]
    │          │           thresholds = {field: 0.75}
    │
    ├─ Step 5: Extract with Strategy ──→ {
    │                                      "data": {...},
    │                                      "is_valid": true,
    │                                      "agent_trace": {...}
    │                                    }
    │
    └─ OUTPUT: JSON Result


7. TESTING WITH DIFFERENT DOCUMENT TYPES
═══════════════════════════════════════════════════════════════════════════════

A. INVOICE DOCUMENTS

  PNG Images:
    python intelligent_client.py --file test_data/invoice_high_quality.png --schema invoice
    python intelligent_client.py --file test_data/invoice_medium_quality.png --schema invoice
    python intelligent_client.py --file test_data/invoice_low_quality.png --schema invoice

  PDF Files:
    python intelligent_client.py --file test_data/pdf/invoice_sample_1.pdf --schema invoice
    python intelligent_client.py --file test_data/pdf/invoice_sample_2.pdf --schema invoice
    python intelligent_client.py --file test_data/pdf/invoice_sample_3.pdf --schema invoice


B. ID CARD DOCUMENTS

  PDF Files:
    python intelligent_client.py --file test_data/pdf/id_card_sample_1.pdf --schema id_card
    python intelligent_client.py --file test_data/pdf/id_card_sample_2.pdf --schema id_card
    python intelligent_client.py --file test_data/pdf/id_card_sample_3.pdf --schema id_card


C. CUSTOM DOCUMENTS

  You can test with your own documents:
    python intelligent_client.py --file /path/to/your/document.pdf --schema invoice


8. TROUBLESHOOTING
═══════════════════════════════════════════════════════════════════════════════

❌ "Port 5555 already in use"
  → Kill existing server: taskkill /PID <pid> /F
  → Or use different port: python -m agentic_doc_mcp.server --socket --port 5556

❌ "Could not connect to server"
  → Make sure server is running in Terminal 1
  → Check firewall allowing localhost:5555

❌ "Module not found: tesseract"
  → Install Tesseract: https://github.com/UB-Mannheim/tesseract/wiki
  → Or use different provider with --provider

❌ "PDF extraction returns 0 fields"
  → Some PDFs are scanned images (not text-based)
  → System will try OCR but may need better training data
  → Try PNG images for testing first

❌ "Unicode/Encoding errors"
  → This is just console output encoding issue
  → JSON output is still valid (save with --output flag)
  → Try running in PowerShell instead of cmd


EXPECTED OUTPUT EXAMPLES
═══════════════════════════════════════════════════════════════════════════════

For a PNG invoice with intelligent agent:

  [AGENT FLOW] Step 1: Performing OCR to get raw text...
  [AGENT STEP] Calling tool: extract_document
  
  [AGENT FLOW] Step 2: Analyzing document quality...
  [AGENT STEP] Calling tool: analyze_document
  [AGENT RESULT] Quality: high
  
  [AGENT FLOW] Step 3: Classifying document type...
  [AGENT STEP] Calling tool: classify_document
  [AGENT RESULT] Type: invoice (confidence: 95%)
  
  [AGENT FLOW] Step 4: Planning extraction strategy...
  [AGENT STEP] Calling tool: plan_extraction
  [AGENT RESULT] Primary strategy: regex_extraction
  [AGENT RESULT] Fallback strategies: pattern_alternatives, contextual
  
  [AGENT FLOW] Step 5: Executing extraction with strategy...
  [AGENT STEP] Calling tool: extract_document
  [AGENT RESULT] Extracted 5 fields
  [AGENT RESULT] Valid: True

  📊 EXTRACTION SUMMARY
  [AGENT] Document Quality: high
  [AGENT] Document Type: invoice (confidence: 95%)
  [AGENT] Extraction Strategy: regex_extraction
  [AGENT] Fields Extracted: 5/5
  [AGENT] Validation: ✅ VALID

  JSON Output: {...}


FILES CREATED/USED
═══════════════════════════════════════════════════════════════════════════════

Core System:
  src/agentic_doc_mcp/server.py           - MCP server with all tools
  src/agentic_doc_mcp/engine.py           - Extraction engine
  src/agentic_doc_mcp/agent.py            - Agentic reasoning engine
  cli_mcp_client.py                       - Simple CLI client
  intelligent_client.py                   - Intelligent agent client

Test Utilities:
  test_all_tools.py                       - Test all 9 MCP tools
  create_pdf_test_data.py                 - Generate PDF test files
  create_test_invoices.py                 - Generate PNG test images

Test Data:
  test_data/invoice_*.png                 - Sample invoice images
  test_data/pdf/invoice_sample_*.pdf      - Sample invoice PDFs
  test_data/pdf/id_card_sample_*.pdf      - Sample ID card PDFs


NEXT STEPS
═══════════════════════════════════════════════════════════════════════════════

1. ✅ Run intelligent agent client with your documents
2. ✅ Test with different document types (invoice, id_card)
3. ✅ Try different OCR providers (--provider flag)
4. ✅ Test with your own documents
5. ✅ Build custom integration using intelligent_client.py as reference
6. ✅ Extend with additional document types and schemas


═══════════════════════════════════════════════════════════════════════════════

Happy extracting! 🚀

═══════════════════════════════════════════════════════════════════════════════
"""
    print(guide)

if __name__ == "__main__":
    print_guide()
