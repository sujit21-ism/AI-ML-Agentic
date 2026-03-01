# Agentic Document Extraction (MCP, Open Source First)

This project is a small, production-minded reference for extracting scanned documents, PDFs, and photos into validated JSON.

It is designed to be:
- Open-source first (Tesseract by default)
- MCP-native (tools exposed through an MCP server)
- Extensible (swap OCR backends to managed providers with minimal code changes)

## What this solves

Input:
- Scanned PDFs
- Image files (JPG, PNG, TIFF, etc.)

Output:
- JSON aligned to a target schema (for example `invoice`)
- Per-field confidence and provenance hints

## Architecture at a glance

1. `OCRProvider` interface normalizes OCR output into a shared model.
2. `TesseractOCRProvider` is the default open-source implementation.
3. `SchemaRegistry` loads JSON schemas and regex-based extraction rules.
4. `ExtractionEngine` converts OCR text into structured data and validates output.
5. `ProviderRegistry` allows plugging in new OCR providers (managed or OSS).
6. `ProviderRouting` reads `config/provider.routing.json` to pick default backend.
7. MCP tools expose the pipeline:
   - `list_schemas`
   - `list_providers`
   - `extract_document`

## Why this is easy to migrate to managed OCR

The extraction and validation pipeline only depends on the `OCRProvider` contract, not on vendor-specific response shapes.

To migrate:
1. Add a provider class (for AWS Textract/Azure Document Intelligence/Google Document AI).
2. Convert vendor response to the shared OCR model.
3. Register the provider in `ProviderRegistry`.
4. Use `provider="<new-provider>"` in MCP tool call.

No change needed in schema validation, extraction logic, or MCP contract.

## Quick start

### 1) Install dependencies

```bash
pip install -e .
```

### 2) Install system OCR binaries (required for Tesseract)

- Tesseract OCR engine
- Poppler (for PDF to image conversion)

Ensure both are in `PATH`.

### 3) Run MCP server

```bash
python -m agentic_doc_mcp.server
```

### 4) Example MCP tool call

Tool: `extract_document`

Arguments:

```json
{
  "file_path": "samples/invoice_sample.png",
  "schema_name": "invoice"
}
```

If `provider` is omitted, the server uses:

```json
{
  "active_provider": "tesseract"
}
```

from `config/provider.routing.json`.

## Project structure

```text
src/agentic_doc_mcp/
  server.py
  engine.py
  models.py
  provider_registry.py
  provider_routing.py
  schema_registry.py
  cli.py
  extractors/
    regex_extractor.py
  providers/
    base.py
    tesseract_provider.py
    managed_stubs.py
schemas/
  invoice.schema.json
  id_card.schema.json
rules/
  invoice.rules.json
  id_card.rules.json
config/
  provider.routing.json
docs/
  migration_to_managed.md
```

## Notes

- This sample is intentionally small and readable.
- Regex extraction is deterministic and easy to audit.
- You can later swap or augment with a local LLM-based extractor if needed.
