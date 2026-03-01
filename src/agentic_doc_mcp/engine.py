from __future__ import annotations

from jsonschema import Draft202012Validator

from agentic_doc_mcp.agent import AgentExtractionResult, ExtractionAgent
from agentic_doc_mcp.extractors import RegexExtractor
from agentic_doc_mcp.models import ExtractionResult
from agentic_doc_mcp.provider_registry import ProviderRegistry
from agentic_doc_mcp.schema_registry import SchemaRegistry


class ExtractionEngine:
    """Coordinates OCR, extraction, and schema validation with agentic reasoning."""

    def __init__(
        self,
        provider_registry: ProviderRegistry,
        schema_registry: SchemaRegistry,
        extractor: RegexExtractor | None = None,
        use_agent: bool = True,
    ) -> None:
        self.provider_registry = provider_registry
        self.schema_registry = schema_registry
        self.extractor = extractor or RegexExtractor()
        self.use_agent = use_agent
        self.agent = ExtractionAgent(self.extractor) if use_agent else None

    def extract_document(
        self,
        file_path: str,
        schema_name: str,
        provider_name: str = "tesseract",
        return_trace: bool = False,
    ) -> ExtractionResult | AgentExtractionResult:
        """
        Extract document with optional agentic reasoning.
        
        Args:
            file_path: Path to document image
            schema_name: Schema to use (invoice, id_card, etc)
            provider_name: OCR provider (tesseract, etc)
            return_trace: Include extraction reasoning trace
            
        Returns:
            ExtractionResult with validation, or AgentExtractionResult with trace
        """
        provider = self.provider_registry.get(provider_name)
        schema = self.schema_registry.get_schema(schema_name)
        rules = self.schema_registry.get_rules(schema_name)

        ocr = provider.extract(file_path)

        if self.use_agent:
            # Use agentic extraction with reasoning
            extracted_data, field_confidence, trace = self.agent.extract_with_reasoning(
                ocr_result=ocr,
                schema=schema,
                rules=rules,
                document_type=schema_name,
            )
        else:
            # Use simple regex extraction (legacy mode)
            extracted_data, field_confidence = self.extractor.extract(ocr.full_text, rules)
            trace = None

        validation_errors = self._validate(schema, extracted_data)

        result = ExtractionResult(
            schema_name=schema_name,
            provider=provider_name,
            source_file=file_path,
            data=extracted_data,
            field_confidence=field_confidence,
            validation_errors=validation_errors,
            is_valid=not validation_errors,
            ocr_metadata=ocr.metadata,
        )

        if return_trace and trace:
            return AgentExtractionResult(result, trace)
        return result

    @staticmethod
    def _validate(schema: dict, data: dict) -> list[str]:
        validator = Draft202012Validator(schema)
        errors = sorted(validator.iter_errors(data), key=lambda e: list(e.path))
        messages = []
        for error in errors:
            field_path = ".".join(str(x) for x in error.absolute_path) or "<root>"
            messages.append(f"{field_path}: {error.message}")
        return messages

