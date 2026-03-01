# Migration Guide: Open Source OCR to Managed OCR

This project is intentionally structured around a stable contract:

- Input: `file_path`
- OCR output contract: `OCRResult`
- Extraction output contract: `ExtractionResult`

## What stays unchanged during migration

- MCP tools and arguments
- JSON schemas in `/schemas`
- Extraction rules in `/rules`
- Validation behavior

## What changes

Only provider implementation in `src/agentic_doc_mcp/providers`.

## Adapter checklist

1. Implement a class inheriting `OCRProvider`.
2. Set provider `name` (for example `aws_textract`).
3. In `extract(file_path)`, call your managed service client.
4. Convert vendor response to:
   - `OCRResult.full_text`
   - `OCRResult.blocks` (`OCRTextBlock` list)
   - `OCRResult.metadata` (provider details, request IDs, model versions)
5. Register adapter in `ProviderRegistry.with_defaults()`.

## Example skeleton

```python
from agentic_doc_mcp.models import OCRResult, OCRTextBlock
from agentic_doc_mcp.providers.base import OCRProvider

class MyManagedProvider(OCRProvider):
    name = "my_managed_ocr"

    def extract(self, file_path: str) -> OCRResult:
        # 1) call managed OCR API
        # 2) map response to OCRTextBlock list
        blocks = [
            OCRTextBlock(text="...", confidence=0.95, page=1, bbox=[0, 0, 100, 20])
        ]
        return OCRResult(
            full_text="...",
            blocks=blocks,
            metadata={"provider": self.name}
        )
```

## Operational recommendation

- Keep the `provider` tool argument environment-driven by deployment stage:
  - local/dev: `tesseract`
  - staging/prod: managed provider key

This lets you switch providers with zero MCP API changes.

