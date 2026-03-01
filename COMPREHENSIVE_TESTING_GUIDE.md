# Agentic Document Extraction System - Comprehensive Testing Guide

## Overview

The Agentic Document Extraction System is a complete document intelligence solution with:
- **9 MCP Tools** for document analysis and extraction
- **Intelligent Agent** that automatically orchestrates tools
- **Multiple Transports**: Subprocess (stdio) and Socket (TCP)
- **Test Data**: PNG images and PDF documents with quality variations
- **Two Client Types**: Simple CLI and Intelligent Agent

---

## Test Data Available

### PNG Images
```
test_data/invoice_high_quality.png       <- Recommended for testing
test_data/invoice_medium_quality.png
test_data/invoice_low_quality.png
```

### PDF Documents (Generated)
```
test_data/pdf/invoice_sample_1.pdf       <- High quality design
test_data/pdf/invoice_sample_2.pdf       <- Medium quality
test_data/pdf/invoice_sample_3.pdf       <- Low quality

test_data/pdf/id_card_sample_1.pdf       <- High quality design
test_data/pdf/id_card_sample_2.pdf       <- Medium quality
test_data/pdf/id_card_sample_3.pdf       <- Low quality
```

Generate test data with:
```bash
python create_pdf_test_data.py
```

---

## Quick Start

### 1️⃣ Simplest Way (One Terminal)
```bash
python intelligent_client.py --file test_data/invoice_high_quality.png --schema invoice
```

**Pros**: Easy, automatic agent orchestration  
**Cons**: Can't see separate server/client logs

### 2️⃣ Recommended (Two Terminals)

**Terminal 1 - Start Server**:
```bash
python -m agentic_doc_mcp.server --socket
```

**Terminal 2 - Run Intelligent Agent**:
```bash
python intelligent_client.py --file test_data/invoice_high_quality.png --schema invoice
```

**Pros**: See separate logs, independent processes, production-ready  
**Cons**: Need two terminals

---

## Available Clients

### Client 1: Simple CLI (Direct Tool Calls)
```bash
# With automatic server spawning
python cli_mcp_client.py --file test_data/invoice_high_quality.png --schema invoice

# With external server
python -m agentic_doc_mcp.server --socket          # Terminal 1
python cli_mcp_client.py --file test_data/invoice_high_quality.png --schema invoice --external-server  # Terminal 2

# Options
--file <path>              # Document path (required)
--schema <type>            # Document type: invoice, id_card
--provider <name>          # OCR provider: tesseract (default), aws_textract, azure_document_intelligence
--external-server          # Use external server mode
--output <file>            # Save JSON result to file
```

### Client 2: Intelligent Agent (Recommended)
```bash
python intelligent_client.py --file test_data/invoice_high_quality.png --schema invoice

# Options
--file <path>              # Document path (required)
--schema <type>            # Document type: invoice, id_card
--provider <name>          # OCR provider: tesseract (default)
--server-host <host>       # Server hostname (default: localhost)
--server-port <port>       # Server port (default: 5555)
--output <file>            # Save JSON result to file
```

---

## Intelligent Agent Workflow

The intelligent agent automatically executes 5 steps:

```
INPUT: document.pdf
  ↓
STEP 1: Perform OCR
  └─ extract_document(basic mode)
  └─ Output: raw_text
  ↓
STEP 2: Analyze Document Quality
  └─ analyze_document()
  └─ Output: quality = "low" | "medium" | "high"
  ↓
STEP 3: Classify Document Type
  └─ classify_document()
  └─ Output: type = "invoice", confidence = 85%
  ↓
STEP 4: Plan Extraction Strategy
  └─ plan_extraction(document_type, quality)
  └─ Output: strategy, fallbacks, confidence_thresholds
  ↓
STEP 5: Execute Intelligent Extraction
  └─ extract_document(use_agent=True, with_trace=True)
  └─ Output: structured JSON with agent_trace
  ↓
OUTPUT: {
  "data": {...extracted fields...},
  "validation": {...field-level validation...},
  "agent_trace": {...reasoning chain...}
}
```

---

## Testing All Tools

Test all 9 available MCP tools:

```bash
# Terminal 1
python -m agentic_doc_mcp.server --socket

# Terminal 2
python test_all_tools.py
```

**Tools tested**:
1. `list_schemas()` - List available document schemas
2. `list_providers()` - List OCR providers
3. `list_extraction_tools()` - List extraction tools
4. `get_runtime_config()` - Get server configuration
5. `get_schema(schema_name)` - Get specific schema
6. `classify_document(document_path)` - Auto-detect type
7. `analyze_document(document_path)` - Analyze quality
8. `plan_extraction(document_type, quality)` - Plan strategy
9. `extract_document(document_path, schema_name)` - Extract fields

---

## Testing Different Document Types

### Invoice Documents

**With PNG Images**:
```bash
python intelligent_client.py --file test_data/invoice_high_quality.png --schema invoice
python intelligent_client.py --file test_data/invoice_medium_quality.png --schema invoice
python intelligent_client.py --file test_data/invoice_low_quality.png --schema invoice
```

**With PDF Documents**:
```bash
python intelligent_client.py --file test_data/pdf/invoice_sample_1.pdf --schema invoice
python intelligent_client.py --file test_data/pdf/invoice_sample_2.pdf --schema invoice
python intelligent_client.py --file test_data/pdf/invoice_sample_3.pdf --schema invoice
```

### ID Card Documents

```bash
python intelligent_client.py --file test_data/pdf/id_card_sample_1.pdf --schema id_card
python intelligent_client.py --file test_data/pdf/id_card_sample_2.pdf --schema id_card
python intelligent_client.py --file test_data/pdf/id_card_sample_3.pdf --schema id_card
```

### Custom Documents

Test with your own documents:
```bash
python intelligent_client.py --file /path/to/your/invoice.pdf --schema invoice
python intelligent_client.py --file /path/to/your/id_card.jpg --schema id_card
```

---

## Expected Output

### Successful Extraction (PNG Invoice)

```
🤖 INTELLIGENT AGENT CLIENT
Connecting to MCP server at localhost:5555...
✅ Connected to server
✅ MCP initialized

🧠 INTELLIGENT AGENTIC EXTRACTION FLOW

Step 1: Performing OCR to get raw text...
  [AGENT STEP] Calling tool: extract_document

Step 2: Analyzing document quality...
  [AGENT STEP] Calling tool: analyze_document
  [AGENT RESULT] Quality: high

Step 3: Classifying document type...
  [AGENT STEP] Calling tool: classify_document
  [AGENT RESULT] Type: invoice, Confidence: 85.0%

Step 4: Planning extraction strategy...
  [AGENT STEP] Calling tool: plan_extraction
  [AGENT RESULT] Primary strategy: regex_extraction

Step 5: Executing extraction with strategy...
  [AGENT STEP] Calling tool: extract_document
  [AGENT RESULT] Extracted 5 fields, Valid: True

📊 EXTRACTION SUMMARY
  Document Quality: high
  Document Type: invoice (confidence: 85.0%)
  Extraction Strategy: regex_extraction
  Fields Extracted: 5/5
  Validation: ✅ VALID

📄 Extracted Data:
{
  "currency": "USD",
  "invoice_number": "INV-2024-001",
  "invoice_date": "2024-01-15",
  "vendor_name": "ACME Corp",
  "total_amount": 1500.00
}
```

### PDF Limitation Note

**⚠️ Generated PDFs Return 0 Fields**

The PDFs generated by `create_pdf_test_data.py` use ReportLab to create vector-based PDFs with professional formatting. However, Tesseract OCR can only extract text from:
- Scanned PDF documents (images)
- PDFs with embedded/searchable text

**Workaround**: Use PNG/JPG images for testing (recommended), or use actual scanned PDFs with text layers.

---

## Troubleshooting

### ❌ "Port 5555 already in use"
```bash
# Find and kill existing process
netstat -ano | findstr :5555
taskkill /PID <pid> /F

# Or use different port
python -m agentic_doc_mcp.server --socket --port 5556
```

### ❌ "Could not connect to server"
- Ensure server is running in Terminal 1
- Check that you haven't changed the port
- Try: `telnet localhost 5555` to verify connection

### ❌ "No module named 'tesseract'"
- Install Tesseract OCR from: https://github.com/UB-Mannheim/tesseract/wiki
- Add to PATH after installation
- Or specify different provider: `--provider google_document_ai`

### ❌ "PDF extraction returns 0 fields"
- This is expected for vector-based PDFs
- Use PNG/JPG images for testing (work perfectly)
- For real PDF testing, use scanned PDFs with text content

### ❌ "Unicode/Encoding errors in console"
- This is just display encoding (JSON is still valid)
- Save output to file: `--output results.json`
- Try PowerShell instead of Command Prompt

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Agentic Document Extraction                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  CLIENTS                                                 │   │
│  ├──────────────────────────────────────────────────────────┤   │
│  │  • cli_mcp_client.py          (simple/direct tool calls) │   │
│  │  • intelligent_client.py      (auto-orchestrates tools)  │   │
│  └──────────────────────────────────────────────────────────┘   │
│                     ↓                    ↓                       │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  TRANSPORTS                                              │   │
│  ├──────────────────────────────────────────────────────────┤   │
│  │  • Subprocess (stdio) - automatic server spawning       │   │
│  │  • Socket (TCP 5555)  - external server mode            │   │
│  └──────────────────────────────────────────────────────────┘   │
│                          ↓                                       │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  MCP SERVER (FastMCP)                                    │   │
│  ├──────────────────────────────────────────────────────────┤   │
│  │  Tools Endpoint:                                          │   │
│  │  • list_schemas / list_providers / list_extraction_tools │   │
│  │  • get_runtime_config / get_schema                       │   │
│  │  • extract_document / analyze_document                   │   │
│  │  • classify_document / plan_extraction                   │   │
│  │                                                           │   │
│  │  Engine:                                                  │   │
│  │  • Document processing pipeline                          │   │
│  │  • Schema registry & validation                          │   │
│  │  • Provider management (Tesseract, AWS, Azure, Google)  │   │
│  └──────────────────────────────────────────────────────────┘   │
│                          ↓                                       │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  EXTRACTION PIPELINE                                     │   │
│  ├──────────────────────────────────────────────────────────┤   │
│  │  1. OCR Text Extraction                                  │   │
│  │  2. Document Quality Analysis                            │   │
│  │  3. Document Type Classification                         │   │
│  │  4. Extraction Strategy Planning                         │   │
│  │  5. Intelligent Field Extraction                         │   │
│  │  6. Schema Validation & Error Handling                   │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Key Files

### Core System
- `src/agentic_doc_mcp/server.py` - MCP server with all tools
- `src/agentic_doc_mcp/engine.py` - Document extraction engine
- `src/agentic_doc_mcp/models.py` - Data models and schemas

### Clients
- `cli_mcp_client.py` - Simple CLI client (direct tool calls)
- `intelligent_client.py` - Intelligent agent client (auto-orchestrates)

### Test Utilities
- `test_all_tools.py` - Test all 9 MCP tools
- `create_pdf_test_data.py` - Generate PDF test files
- `create_test_invoices.py` - Generate PNG test images

### Configuration
- `config/provider.routing.json` - OCR provider configuration
- `schemas/invoice.schema.json` - Invoice document schema
- `schemas/id_card.schema.json` - ID card document schema
- `rules/invoice.rules.json` - Extraction rules for invoices
- `rules/id_card.rules.json` - Extraction rules for ID cards

---

## Next Steps

1. ✅ Run intelligent agent with test data
2. ✅ Test with different document types
3. ✅ Try different OCR providers
4. ✅ Test with your own documents
5. ✅ Build custom integration using `intelligent_client.py` as reference
6. ✅ Extend with additional document types

---

## Support

For issues or questions:
- Check [TROUBLESHOOTING](#troubleshooting) section above
- Enable verbose logging: server logs appear in Terminal 1
- Save JSON output for debugging: `--output debug.json`
- Check `README.md` for additional documentation

---

**Happy extracting! 🚀**
