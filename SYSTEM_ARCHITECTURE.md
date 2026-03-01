# System Architecture & Data Flow

## High-Level Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                     AGENTIC DOCUMENT EXTRACTION SYSTEM                │
┌──────────────────────────────────────────────────────────────────────┐
│                                                                        │
│  ┌───────────────────────────────────────────────────────────────┐   │
│  │  CLIENT LAYER                                                 │   │
│  ├───────────────────────────────────────────────────────────────┤   │
│  │                                                                │   │
│  │  ┌─────────────────────────┐   ┌─────────────────────────┐   │   │
│  │  │   Simple CLI Client     │   │   Intelligent Agent     │   │   │
│  │  │  (cli_mcp_client.py)    │   │ (intelligent_client.py) │   │   │
│  │  │                         │   │                         │   │   │
│  │  │  • Direct tool calls    │   │  • Auto analyzes quality│   │   │
│  │  │  • Manual tool selection│   │  • Auto classifies type │   │   │
│  │  │  • Single operation     │   │  • Auto plans strategy  │   │   │
│  │  │                         │   │  • Executes intelligently
│  │  │  For: Testing specific  │   │                         │   │   │
│  │  │        tools directly   │   │  For: Automatic document│   │   │
│  │  │                         │   │        extraction       │   │   │
│  │  └─────────────────────────┘   └─────────────────────────┘   │   │
│  │                                                                │   │
│  └───────────────────────────────────────────────────────────────┘   │
│                      │                    │                           │
│                      └────────┬───────────┘                           │
│                               │                                       │
│                          JSON-RPC 2.0                                │
│                        (Protocol Layer)                              │
│                               │                                       │
│  ┌────────────────────────────▼───────────────────────────────────┐  │
│  │  TRANSPORT LAYER                                               │  │
│  ├────────────────────────────────────────────────────────────────┤  │
│  │                                                                 │  │
│  │  Mode 1: Subprocess (stdio)         Mode 2: Socket (TCP)       │  │
│  │  ├─ Client spawns server            ├─ Server: port 5555      │  │
│  │  ├─ All logs in one terminal        ├─ Client: connects via TCP
│  │  ├─ Easy for simple tests           ├─ Separate logs          │  │
│  │  └─ Automatic cleanup               └─ Production-ready       │  │
│  │                                                                 │  │
│  └────────────────────────────────────────────────────────────────┘  │
│                               │                                       │
│                               ▼                                       │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │  MCP SERVER (FastMCP)                                          │  │
│  ├────────────────────────────────────────────────────────────────┤  │
│  │                                                                 │  │
│  │  Tool Dispatcher ──────────┬──────────────────┬─────────────┐  │  │
│  │                            │                  │             │  │  │
│  │  ┌───────────────────┐  ┌──▼────────┐  ┌─────▼────┐  ┌────▼──┐ │  │
│  │  │  List/Info Tools  │  │  Analysis │  │Extraction│  │Planning
│  │  ├───────────────────┤  │   Tools   │  │  Tools   │  │Tools   │ │  │
│  │  │                   │  │           │  │          │  │        │ │  │
│  │  │ • list_schemas    │  │ • analyze │  │ • extract│  │ • plan │ │  │
│  │  │ • list_providers  │  │ • classify│  │ document │  │extrac  │ │  │
│  │  │ • list_tools      │  │           │  │          │  │tion    │ │  │
│  │  │ • get_config      │  │           │  │          │  │        │ │  │
│  │  │ • get_schema      │  │           │  │          │  │        │ │  │
│  │  └───────────────────┘  └───────────┘  └──────────┘  └────────┘ │  │
│  │                                                                 │  │
│  └────────────────────────────────────────────────────────────────┘  │
│                               │                                       │
│                               ▼                                       │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │  EXTRACTION ENGINE (engine.py)                                 │  │
│  ├────────────────────────────────────────────────────────────────┤  │
│  │                                                                 │  │
│  │  ┌──────────────────────────┐                                  │  │
│  │  │  1. OCR Text Extraction  │                                  │  │
│  │  │     └─ Provider Router    │                                  │  │
│  │  │        ├─ Tesseract       │                                  │  │
│  │  │        ├─ AWS Textract    │                                  │  │
│  │  │        ├─ Azure DI        │                                  │  │
│  │  │        └─ Google DocAI    │                                  │  │
│  │  └──────────────────────────┘                                  │  │
│  │           │                                                    │  │
│  │  ┌────────▼──────────────────┐                                 │  │
│  │  │ 2. Quality Analysis        │                                 │  │
│  │  │    └─ Text volume check     │                                 │  │
│  │  │    └─ OCR confidence check  │                                 │  │
│  │  │    └─ Quality rating        │                                 │  │
│  │  └────────────────────────────┘                                 │  │
│  │           │                                                    │  │
│  │  ┌────────▼──────────────────┐                                 │  │
│  │  │ 3. Type Classification     │                                 │  │
│  │  │    └─ Pattern matching      │                                 │  │
│  │  │    └─ ML algorithm         │                                 │  │
│  │  │    └─ Confidence score     │                                 │  │
│  │  └────────────────────────────┘                                 │  │
│  │           │                                                    │  │
│  │  ┌────────▼──────────────────┐                                 │  │
│  │  │ 4. Strategy Planning       │                                 │  │
│  │  │    └─ Quality + Type       │                                 │  │
│  │  │    └─ Select primary       │                                 │  │
│  │  │    └─ Define fallbacks     │                                 │  │
│  │  │    └─ Set thresholds       │                                 │  │
│  │  └────────────────────────────┘                                 │  │
│  │           │                                                    │  │
│  │  ┌────────▼──────────────────┐                                 │  │
│  │  │ 5. Field Extraction        │                                 │  │
│  │  │    └─ Strategy selection    │                                 │  │
│  │  │    └─ Regex/Patterns        │                                 │  │
│  │  │    └─ Context analysis      │                                 │  │
│  │  │    └─ Confidence scoring    │                                 │  │
│  │  └────────────────────────────┘                                 │  │
│  │           │                                                    │  │
│  │  ┌────────▼──────────────────┐                                 │  │
│  │  │ 6. Validation & Formatting │                                 │  │
│  │  │    └─ Schema validation     │                                 │  │
│  │  │    └─ Type conversion       │                                 │  │
│  │  │    └─ Error handling        │                                 │  │
│  │  │    └─ Agent trace logging   │                                 │  │
│  │  └────────────────────────────┘                                 │  │
│  │                                                                 │  │
│  └────────────────────────────────────────────────────────────────┘  │
│                               │                                       │
│                               ▼                                       │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │  EXTERNAL RESOURCES                                            │  │
│  ├────────────────────────────────────────────────────────────────┤  │
│  │                                                                 │  │
│  │  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐   │  │
│  │  │  Document      │  │  Schemas       │  │  Extraction    │   │  │
│  │  │  Input Files   │  │  & Rules       │  │  Logs          │   │  │
│  │  │                │  │                │  │                │   │  │
│  │  │ • *.png        │  │ • invoice      │  │ • stdout       │   │  │
│  │  │ • *.pdf        │  │   .schema.json │  │ • stderr       │   │  │
│  │  │ • *.jpg        │  │ • id_card      │  │ • result.json  │   │  │
│  │  │                │  │   .schema.json │  │ • agent_trace  │   │  │
│  │  │                │  │                │  │                │   │  │
│  │  └────────────────┘  └────────────────┘  └────────────────┘   │  │
│  │                                                                 │  │
│  └────────────────────────────────────────────────────────────────┘  │
│                                                                        │
└────────────────────────────────────────────────────────────────────────┘
```

## Intelligent Agent Workflow

```
START
  │
  ├─► INPUT: Document Path + Schema Name
  │
  ├─► STEP 1: EXTRACT RAW TEXT (OCR)
  │   └─ Tool: extract_document(basic_mode=True)
  │   └─ Input: File path
  │   └─ Output: raw_text, text_length, confidence
  │
  ├─► STEP 2: ANALYZE QUALITY
  │   └─ Tool: analyze_document()
  │   └─ Analysis:
  │      ├─ Text volume check
  │      ├─ OCR confidence
  │      └─ Output: "low" | "medium" | "high"
  │
  ├─► STEP 3: CLASSIFY DOCUMENT
  │   └─ Tool: classify_document()
  │   └─ Analysis:
  │      ├─ Pattern matching
  │      ├─ Keyword detection
  │      └─ Output: type, confidence %
  │
  ├─► STEP 4: PLAN EXTRACTION STRATEGY
  │   └─ Tool: plan_extraction(type, quality)
  │   └─ Planning based on:
  │      ├─ Document type detected
  │      ├─ Quality assessment
  │      └─ Output: strategy, fallbacks, thresholds
  │
  ├─► STEP 5: EXECUTE INTELLIGENT EXTRACTION
  │   └─ Tool: extract_document(use_strategy=True)
  │   └─ Execution:
  │      ├─ Apply planned strategy
  │      ├─ Use fallback methods if needed
  │      ├─ Score each field
  │      └─ Validate against schema
  │
  ├─► OUTPUT: Structured JSON Result
  │   ├─ Extracted data
  │   ├─ Validation results
  │   ├─ Confidence scores
  │   └─ Agent trace (reasoning chain)
  │
  └─► END
```

## Data Flow - PNG Document Example

```
INPUT: test_data/invoice_high_quality.png

STEP 1: OCR Extraction
  ┌─ tesseract_provider.extract_text()
  ├─ Image: PNG (raster)
  ├─ OCR: Read pixels → text
  └─ Output: "Invoice INV-2024-001 Date: 2024-01-15 ..."

STEP 2: Quality Analysis
  ┌─ Analyze text
  ├─ Text length: 250 chars
  ├─ Average confidence: 82%
  └─ Output: Quality = "medium"

STEP 3: Document Classification
  ┌─ Match patterns
  ├─ Found: "Invoice" (90% match)
  ├─ Found: Date pattern (95% match)
  ├─ Found: Currency symbol (85% match)
  └─ Output: Type = "invoice" (88% confidence)

STEP 4: Strategy Planning
  ┌─ Input: type="invoice", quality="medium"
  ├─ Primary strategy: regex_extraction
  ├─ Alternative strategies:
  │  ├─ pattern_alternatives
  │  └─ contextual_inference
  └─ Output: Plan created

STEP 5: Intelligent Extraction
  ┌─ Apply strategy: regex_extraction
  ├─ Field 1: currency (regex match) → "USD" ✓
  ├─ Field 2: invoice_number → "INV-2024-001" ✓
  ├─ Field 3: invoice_date → "2024-01-15" ✓
  ├─ Field 4: vendor_name → "ACME Corp" ✓
  ├─ Field 5: total_amount → "1500.00" ✓
  └─ Output: 5/5 fields extracted ✓

VALIDATION
  ├─ Schema check: All fields present
  ├─ Type validation: All types match
  ├─ Required fields: All satisfied
  └─ Output: Valid ✓

RESULT JSON
{
  "was_successful": true,
  "document_type": "invoice",
  "document_quality": "medium",
  "fields_detected": 5,
  "fields_valid": 5,
  "data": {
    "currency": "USD",
    "invoice_number": "INV-2024-001",
    "invoice_date": "2024-01-15",
    "vendor_name": "ACME Corp",
    "total_amount": 1500.00
  },
  "validation": {...},
  "agent_trace": {...}
}
```

## Tool Call Sequence (Intelligent Agent)

```
CLIENT                          SERVER                  OCR PROVIDER
  │                               │                           │
  ├─ connect() ─────────────────────►                         │
  │                               │                           │
  ├─ initialize() ─────────────────►                          │
  │                               │                           │
  ├─ extract_document() ───────────┤►  extract_text() ──────────►
  │                               │                      (PNG)
  │                               │ (Tesseract OCR)
  │◄─ {raw_text, ...} ────────────┤                           │
  │                               │                           │
  ├─ analyze_document() ──────────────►  analyze() ───────────────►
  │                               │  (quality check)         │
  │◄─ {quality: "medium"} ────────┤                           │
  │                               │                           │
  ├─ classify_document() ────────────►  classify() ───────────────►
  │                               │  (type detection)      │
  │◄─ {type: "invoice", conf: 85%} ┤                        │
  │                               │                           │
  ├─ plan_extraction() ──────────────► plan() ────────────────────►
  │                               │  (strategy planning)    │
  │◄─ {strategy: "regex", ...} ───┤                           │
  │                               │                           │
  ├─ extract_document() ────────────┤► extract_with_strategy() ───►
  │                               │  (intelligent mode)     │
  │◄─ {fields: 5, valid: true} ───┤                           │
  │                               │                           │
  └─ DONE                         └─ DONE

Result: 5 fields extracted, valid JSON returned to client
```

## Test Data Organization

```
workspace/
├── test_data/
│   ├── invoice_high_quality.png       (53 KB)
│   ├── invoice_medium_quality.png     (53 KB)
│   ├── invoice_low_quality.png        (53 KB)
│   └── pdf/
│       ├── invoice_sample_1.pdf       (3.0 KB high quality)
│       ├── invoice_sample_2.pdf       (3.0 KB medium)
│       ├── invoice_sample_3.pdf       (3.0 KB low)
│       ├── id_card_sample_1.pdf       (2.5 KB high quality)
│       ├── id_card_sample_2.pdf       (2.5 KB medium)
│       └── id_card_sample_3.pdf       (2.5 KB low)
│
├── config/
│   └── provider.routing.json          (OCR provider config)
│
├── schemas/
│   ├── invoice.schema.json            (Invoice field definitions)
│   └── id_card.schema.json            (ID Card field definitions)
│
├── rules/
│   ├── invoice.rules.json             (Extraction patterns)
│   └── id_card.rules.json             (Extraction patterns)
│
├── src/
│   └── agentic_doc_mcp/
│       ├── server.py                  (MCP Server)
│       ├── engine.py                  (Extraction Pipeline)
│       ├── provider_registry.py        (OCR Providers)
│       └── schema_registry.py          (Schema Definitions)
│
├── cli_mcp_client.py                  (Simple Client)
├── intelligent_client.py               (Smart Client)
├── test_all_tools.py                  (Tool Tester)
├── create_pdf_test_data.py             (PDF Generator)
├── create_test_invoices.py             (PNG Generator)
├── verify_test_data.py                 (Data Verifier)
│
└── Documentation/
    ├── COMPREHENSIVE_TESTING_GUIDE.md  (Full guide)
    ├── TESTING_GUIDE.py                (Printable guide)
    ├── QUICK_REFERENCE.py              (Command reference)
    └── PDF_TEST_SUMMARY.md             (This session summary)
```

## Provider Architecture

```
Provider Registry
├── Tesseract (Default)
│   ├── Interface: pytesseract
│   ├── Input: Image file path
│   ├── Output: Extracted text
│   └─ Use case: PNG/JPG images
│
├── AWS Textract (Managed)
│   ├── Interface: boto3
│   ├── Input: S3 URI or bytes
│   ├── Output: Extracted data + confidence
│   └─ Use case: Cloud-based extraction
│
├── Azure Document Intelligence (Managed)
│   ├── Interface: azure-ai-documentintelligence
│   ├── Input: Document bytes
│   ├── Output: Structured fields
│   └─ Use case: Complex document layouts
│
└── Google Document AI (Managed)
    ├── Interface: google-cloud-documentai
    ├── Input: GCS URI or bytes
    ├── Output: Structured extraction
    └─ Use case: Multi-language documents
```

---

This architecture enables:
✅ Flexible document processing with multiple OCR providers
✅ Intelligent strategy selection based on document analysis
✅ Both simple direct tool calls and complex agent orchestration
✅ Separate client/server for production deployments
✅ Comprehensive logging for debugging and monitoring
