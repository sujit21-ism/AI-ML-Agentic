# Important Concepts and Technology Choices

## Core concepts in this solution

1. MCP Tools
- `extract_document` is the automation entrypoint exposed via MCP.
- Any MCP-compatible client can call this tool with schema/provider arguments.

2. Provider abstraction
- `OCRProvider` is the key interface.
- This isolates OCR backend differences from extraction/validation logic.

3. Contract normalization
- Each backend must return `OCRResult` and `OCRTextBlock` only.
- That keeps pipeline logic stable across providers.

4. Schema-first extraction
- Output is validated against JSON Schema from `/schemas`.
- This prevents malformed output and catches missing required fields.

5. Rule-driven mapping
- Regex rules in `/rules` map OCR text to business fields.
- Rules are configurable per document type and easy to review.

6. Config-driven backend selection
- `config/provider.routing.json` controls default provider.
- Switching backend is an ops configuration change.

7. Confidence and auditability
- Field-level confidence is included in the output.
- OCR metadata and validation errors are returned for governance.

## Technology options

## Open-source stack (implemented)
- OCR: Tesseract + pdf2image
- Orchestration: MCP Python server (`FastMCP`)
- Validation: `jsonschema`
- Data model: `pydantic`

Pros:
- No vendor lock-in
- Low per-call cost
- Full control over data residency

Cons:
- Lower OCR quality on difficult documents vs top managed services
- More operations burden (binaries, scaling, tuning)

## Managed OCR options (ready to plug in)
- AWS Textract
- Azure Document Intelligence
- Google Document AI

Pros:
- Better accuracy on noisy/complex layouts
- Strong enterprise features and SLAs

Cons:
- Higher cost
- Vendor coupling if not abstracted

## Best practical strategy

Start OSS-first with this architecture, then migrate selectively:
1. Keep this MCP contract stable.
2. Implement one managed provider adapter when quality/SLA requires it.
3. Switch `active_provider` in config.

This gives fast initial delivery, low lock-in, and a clean path to enterprise scale.

