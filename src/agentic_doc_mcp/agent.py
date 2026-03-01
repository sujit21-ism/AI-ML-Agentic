"""
Agent loop for intelligent document extraction.
Uses tools to reason about and extract information adaptively.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from agentic_doc_mcp.extractors import RegexExtractor
from agentic_doc_mcp.models import ExtractionResult, OCRResult
from agentic_doc_mcp.tools import AgentTools, DocumentTools


@dataclass
class ExtractionStep:
    """Records a single step in the extraction process."""
    step_number: int
    action: str  # "analyze", "extract", "validate", "fallback"
    field_name: str | None = None
    result: dict[str, Any] = field(default_factory=dict)
    confidence: float = 0.0
    reasoning: str = ""


@dataclass
class ExtractionTrace:
    """Complete trace of extraction process for explainability."""
    steps: list[ExtractionStep] = field(default_factory=list)
    strategy: dict[str, Any] = field(default_factory=dict)
    ocr_quality: dict[str, Any] = field(default_factory=dict)
    total_time_ms: float = 0.0
    success_rate: float = 0.0  # Percentage of fields successfully extracted


class ExtractionAgent:
    """
    Agentic orchestrator for document field extraction.
    Makes intelligent decisions based on OCR quality and extraction confidence.
    """

    def __init__(self, extractor: RegexExtractor | None = None):
        self.extractor = extractor or RegexExtractor()
        self.document_tools = DocumentTools()
        self.agent_tools = AgentTools()
        self.trace: ExtractionTrace | None = None

    def extract_with_reasoning(
        self,
        ocr_result: OCRResult,
        schema: dict[str, Any],
        rules: dict[str, Any],
        document_type: str = "invoice",
    ) -> tuple[dict[str, Any], dict[str, float], ExtractionTrace]:
        """
        Extract document fields with full reasoning trace.
        
        Returns:
            - extracted_data: Extracted field values
            - confidence_scores: Per-field confidence
            - trace: Complete reasoning trace
        """
        import time
        start_time = time.time()

        self.trace = ExtractionTrace()
        extracted_data: dict[str, Any] = {}
        confidence_scores: dict[str, float] = {}

        # Step 1: Analyze OCR Quality
        ocr_quality = self.document_tools.analyze_ocr_quality(ocr_result)
        self.trace.ocr_quality = ocr_quality
        self.trace.steps.append(
            ExtractionStep(
                step_number=1,
                action="analyze",
                result=ocr_quality,
                reasoning=f"OCR quality is {ocr_quality['quality_rating']}"
            )
        )

        # Step 2: Classify Document
        doc_classification = self.document_tools.classify_document_type(ocr_result.full_text)
        self.trace.steps.append(
            ExtractionStep(
                step_number=2,
                action="classify",
                result=doc_classification,
                confidence=doc_classification["confidence"],
                reasoning=f"Detected {doc_classification['document_type']} with {doc_classification['confidence']:.2%} confidence"
            )
        )

        # Step 3: Plan Extraction Strategy
        schema_fields = schema.get("required", [])
        strategy = self.agent_tools.plan_extraction_strategy(
            document_type,
            ocr_quality,
            schema_fields
        )
        self.trace.strategy = strategy

        # Step 4: Extract Fields with Fallbacks
        fields_config = rules.get("fields", {})
        constants = rules.get("constants", {})
        
        # Add constants to extracted data
        extracted_data.update(constants)
        confidence_scores.update({k: 1.0 for k in constants})

        step_num = 3
        for field_name in strategy.get("priority_order", schema_fields):
            if field_name not in fields_config:
                continue

            field_config = fields_config[field_name]
            patterns = field_config.get("patterns", [])
            confidence_threshold = strategy["confidence_thresholds"].get(field_name, 0.60)

            # Try primary extraction
            result = self.document_tools.extract_field_with_confidence(
                ocr_result.full_text,
                field_name,
                patterns,
                field_config.get("type", "string")
            )

            self.trace.steps.append(
                ExtractionStep(
                    step_number=step_num,
                    action="extract",
                    field_name=field_name,
                    result=result,
                    confidence=result["confidence"],
                    reasoning=f"Primary extraction: {result['strategy']}"
                )
            )
            step_num += 1

            if result["confidence"] >= confidence_threshold and result["value"] is not None:
                # Extraction succeeded
                extracted_data[field_name] = result["value"]
                confidence_scores[field_name] = result["confidence"]
            else:
                # Try fallbacks
                for fallback_strategy in strategy.get("fallback_strategies", []):
                    if fallback_strategy == "pattern_alternatives":
                        alt_patterns = self._get_alternative_patterns(field_name)
                        alt_result = self.document_tools.extract_field_with_confidence(
                            ocr_result.full_text,
                            field_name,
                            alt_patterns,
                            field_config.get("type", "string")
                        )
                        
                        self.trace.steps.append(
                            ExtractionStep(
                                step_number=step_num,
                                action="fallback",
                                field_name=field_name,
                                result=alt_result,
                                confidence=alt_result["confidence"],
                                reasoning=f"Alternative pattern fallback"
                            )
                        )
                        step_num += 1

                        if alt_result["confidence"] >= confidence_threshold and alt_result["value"] is not None:
                            extracted_data[field_name] = alt_result["value"]
                            confidence_scores[field_name] = alt_result["confidence"]
                            break

            # Apply default if still not found
            if field_name not in extracted_data and "default" in field_config:
                extracted_data[field_name] = field_config["default"]
                confidence_scores[field_name] = field_config.get("default_confidence", 0.40)

        # Step 5: Validate Extracted Data
        field_type_map = {
            k: v.get("type", "string")
            for k, v in fields_config.items()
        }
        validation_result = self.document_tools.validate_field_consistency(
            extracted_data,
            schema_fields,
            field_type_map
        )
        self.trace.steps.append(
            ExtractionStep(
                step_number=step_num,
                action="validate",
                result=validation_result,
                reasoning="Validating completeness and type consistency"
            )
        )

        # Calculate success rate
        successful_fields = sum(1 for f in schema_fields if f in extracted_data and extracted_data[f] is not None)
        self.trace.success_rate = successful_fields / len(schema_fields) if schema_fields else 0.0
        self.trace.total_time_ms = (time.time() - start_time) * 1000

        return extracted_data, confidence_scores, self.trace

    def _get_alternative_patterns(self, field_name: str) -> list[str]:
        """Generate more lenient alternative patterns for a field."""
        patterns_map = {
            "vendor_name": [
                r"(?im)^vendor[:\-\s]*(.+?)$",
                r"(?i)from\s+([a-z\s]+?)(?=\n|$)",
                r"(?i)seller\s*[:\-]\s*(.+)"
            ],
            "invoice_number": [
                r"(?i)(?:inv|no)[^\w]*([a-z0-9\-]+)",
                r"(?i)#\s*([a-z0-9\-]+)",
                r"^[A-Z]{2,4}[0-9\-]{4,}"
            ],
            "total_amount": [
                r"(?i)(?:total|due)[^$]*\$?\s*([0-9,.]+)",
                r"(?i)amount[^$]*\$?\s*([0-9,.]+)"
            ],
            "invoice_date": [
                r"(?i)date[^\d]*([0-9]{1,4}[/\-][0-9]{1,2}[/\-][0-9]{2,4})",
                r"([0-9]{1,4}[/\-][0-9]{1,2}[/\-][0-9]{2,4})"
            ]
        }
        return patterns_map.get(field_name, [])


class AgentExtractionResult:
    """Enhanced extraction result with agent reasoning."""

    def __init__(
        self,
        extraction_result: ExtractionResult,
        trace: ExtractionTrace
    ):
        self.extraction_result = extraction_result
        self.trace = trace

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary including reasoning trace."""
        return {
            **self.extraction_result.model_dump(),
            "agent_trace": {
                "ocr_quality": self.trace.ocr_quality,
                "strategy": self.trace.strategy,
                "steps": [
                    {
                        "step": s.step_number,
                        "action": s.action,
                        "field": s.field_name,
                        "confidence": s.confidence,
                        "reasoning": s.reasoning
                    }
                    for s in self.trace.steps
                ],
                "success_rate": f"{self.trace.success_rate:.1%}",
                "extraction_time_ms": f"{self.trace.total_time_ms:.2f}"
            }
        }
