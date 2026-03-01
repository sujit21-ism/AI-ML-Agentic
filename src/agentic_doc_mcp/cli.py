from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

# Auto-detect Tesseract on Windows if not in PATH
if sys.platform == "win32":
    tesseract_paths = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    ]
    for path in tesseract_paths:
        if Path(path).exists():
            import pytesseract
            pytesseract.pytesseract.pytesseract_path = path
            break

from agentic_doc_mcp.engine import ExtractionEngine
from agentic_doc_mcp.provider_registry import ProviderRegistry
from agentic_doc_mcp.provider_routing import ProviderRouting
from agentic_doc_mcp.schema_registry import SchemaRegistry


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract structured JSON from scanned docs."
    )
    parser.add_argument("--file", required=True, help="Path to input PDF/image")
    parser.add_argument(
        "--schema", default="invoice", help="Schema name in /schemas directory"
    )
    parser.add_argument(
        "--provider",
        default=None,
        help="OCR provider key from registry. If omitted, use routing config.",
    )
    parser.add_argument(
        "--agent",
        action="store_true",
        default=True,
        help="Use agentic extraction with reasoning (default: True)",
    )
    parser.add_argument(
        "--trace",
        action="store_true",
        help="Include extraction reasoning trace in output",
    )
    parser.add_argument(
        "--legacy",
        action="store_true",
        help="Use legacy extraction mode without agent reasoning",
    )
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[2]
    schema_registry = SchemaRegistry(
        schema_dir=project_root / "schemas",
        rules_dir=project_root / "rules",
    )
    provider_registry = ProviderRegistry.with_defaults()
    routing = ProviderRouting(project_root / "config" / "provider.routing.json")
    engine = ExtractionEngine(
        provider_registry=provider_registry,
        schema_registry=schema_registry,
        use_agent=not args.legacy,
    )
    provider = args.provider or routing.active_provider

    result = engine.extract_document(
        file_path=args.file,
        schema_name=args.schema,
        provider_name=provider,
        return_trace=args.trace,
    )
    print(json.dumps(result.to_dict() if hasattr(result, 'to_dict') else result.model_dump(), indent=2))


if __name__ == "__main__":
    main()
