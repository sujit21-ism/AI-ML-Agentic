"""
Tool definitions for agentic document processing.
Each tool is a discrete, testable unit of work that can be composed by agents.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Callable

from agentic_doc_mcp.models import OCRResult


@dataclass
class ToolInput:
    """Schema for tool input parameters."""
    name: str
    description: str
    required: list[str]
    properties: dict[str, dict[str, str]]


@dataclass
class ToolOutput:
    """Schema for tool output."""
    type: str
    description: str


@dataclass
class Tool:
    """Represents an agentic tool with schema and implementation."""
    name: str
    description: str
    input_schema: ToolInput
    output_schema: ToolOutput
    execute: Callable[[dict], dict]


class DocumentTools:
    """Granular tools for document analysis and extraction."""

    @staticmethod
    def analyze_ocr_quality(ocr_result: OCRResult) -> dict[str, Any]:
        """
        Analyze OCR quality metrics.
        
        Returns:
            - average_confidence: Float between 0-1
            - block_count: Number of text blocks detected
            - quality_rating: "low" | "medium" | "high"
            - character_count: Total characters extracted
        """
        if not ocr_result.blocks:
            return {
                "average_confidence": 0.0,
                "block_count": 0,
                "quality_rating": "low",
                "character_count": 0,
                "recommendation": "No text detected. Check image quality."
            }

        avg_conf = sum(b.confidence for b in ocr_result.blocks) / len(ocr_result.blocks)
        char_count = len(ocr_result.full_text)
        
        if avg_conf >= 0.85:
            rating = "high"
        elif avg_conf >= 0.70:
            rating = "medium"
        else:
            rating = "low"

        return {
            "average_confidence": round(avg_conf, 3),
            "block_count": len(ocr_result.blocks),
            "quality_rating": rating,
            "character_count": char_count,
            "recommendation": f"OCR quality is {rating}. " + (
                "Proceed with standard extraction." if rating == "high"
                else "Consider retry with image enhancement." if rating == "medium"
                else "Image quality is poor. Extraction may fail."
            )
        }

    @staticmethod
    def extract_field_with_confidence(
        ocr_text: str,
        field_name: str,
        patterns: list[str],
        field_type: str = "string"
    ) -> dict[str, Any]:
        """
        Extract a single field using multiple pattern fallbacks.
        
        Returns:
            - value: Extracted value (or null if not found)
            - confidence: Extraction confidence
            - pattern_used: Which pattern matched
            - strategy: Which extraction approach succeeded
        """
        for idx, pattern in enumerate(patterns):
            try:
                flags = re.MULTILINE | re.IGNORECASE
                match = re.search(pattern, ocr_text, flags)
                if match:
                    group_idx = 1 if match.lastindex and match.lastindex > 0 else 0
                    try:
                        raw_value = match.group(group_idx)
                    except IndexError:
                        raw_value = match.group(0)
                    
                    return {
                        "field": field_name,
                        "value": raw_value.strip() if raw_value else None,
                        "confidence": 0.85 + (idx * 0.01),  # Higher confidence for earlier patterns
                        "pattern_used": idx,
                        "strategy": "regex_match",
                        "matched_text": match.group(0)
                    }
            except Exception:
                continue

        return {
            "field": field_name,
            "value": None,
            "confidence": 0.0,
            "pattern_used": None,
            "strategy": "not_found",
            "recommendation": f"No patterns matched for {field_name}. Check OCR or patterns."
        }

    @staticmethod
    def classify_document_type(ocr_text: str) -> dict[str, Any]:
        """
        Auto-detect document type from OCR content.
        
        Returns:
            - document_type: Detected type ("invoice", "id_card", "unknown")
            - confidence: Classification confidence
            - indicators: What signals indicate this type
        """
        text_lower = ocr_text.lower()
        
        invoice_keywords = ["invoice", "total", "subtotal", "payment", "amount due", "billing"]
        id_keywords = ["id number", "date of birth", "identification", "driver", "license", "passport"]
        
        invoice_score = sum(1 for kw in invoice_keywords if kw in text_lower)
        id_score = sum(1 for kw in id_keywords if kw in text_lower)
        
        if invoice_score > id_score and invoice_score > 0:
            return {
                "document_type": "invoice",
                "confidence": min(0.95, 0.5 + (invoice_score * 0.15)),
                "indicators": [kw for kw in invoice_keywords if kw in text_lower]
            }
        elif id_score > 0:
            return {
                "document_type": "id_card",
                "confidence": min(0.95, 0.5 + (id_score * 0.15)),
                "indicators": [kw for kw in id_keywords if kw in text_lower]
            }
        else:
            return {
                "document_type": "unknown",
                "confidence": 0.0,
                "indicators": [],
                "recommendation": "Document type unclear. Provide schema hint."
            }

    @staticmethod
    def validate_field_consistency(
        extracted_data: dict[str, Any],
        schema_required_fields: list[str],
        field_type_map: dict[str, str]
    ) -> dict[str, Any]:
        """
        Validate extracted field values for consistency and completeness.
        
        Returns:
            - is_valid: Boolean
            - missing_fields: List of required fields not extracted
            - type_errors: Fields with incorrect types
            - suggestions: How to fix issues
        """
        missing = [f for f in schema_required_fields if f not in extracted_data or extracted_data[f] is None]
        type_errors = []
        
        for field, value in extracted_data.items():
            if value is None:
                continue
            expected_type = field_type_map.get(field, "string")
            
            if expected_type == "number" and not isinstance(value, (int, float)):
                type_errors.append(f"{field}: expected number, got {type(value).__name__}")
            elif expected_type == "string" and not isinstance(value, str):
                type_errors.append(f"{field}: expected string, got {type(value).__name__}")
        
        return {
            "is_valid": len(missing) == 0 and len(type_errors) == 0,
            "missing_fields": missing,
            "type_errors": type_errors,
            "suggestions": [
                f"Extract missing field: {f}" for f in missing
            ] + [f"Fix type error: {e}" for e in type_errors]
        }

    @staticmethod
    def suggest_alternative_extraction(
        field_name: str,
        ocr_text: str,
        failed_patterns: list[str],
        context: dict[str, Any]
    ) -> dict[str, Any]:
        """
        Generate alternative extraction strategies when patterns fail.
        
        Returns:
            - suggested_patterns: New patterns to try
            - alternative_strategies: Non-regex approaches
            - manual_intervention: Whether human review needed
        """
        suggestions = {
            "suggested_patterns": [],
            "alternative_strategies": [],
            "manual_intervention": False,
            "explanation": ""
        }

        # Generate more lenient patterns
        if field_name == "vendor_name":
            suggestions["suggested_patterns"] = [
                r"(?im)^vendor[:\-\s]*(.+?)$",
                r"(?i)from\s+([a-z\s]+?)(?=\n|$)",
                r"(?i)billed?\s+by\s+([a-z\s]+)"
            ]
        elif field_name == "invoice_number":
            suggestions["suggested_patterns"] = [
                r"(?i)(?:inv|invoice)[^\w]*([a-z0-9\-]+)",
                r"(?i)#\s*([a-z0-9\-]+)",
                r"^\s*([A-Z]{2,4}[0-9\-]{4,})"
            ]
        
        # Suggest alternative strategies
        suggestions["alternative_strategies"] = [
            {
                "strategy": "positional",
                "description": "Field might be in predictable location on document"
            },
            {
                "strategy": "contextual",
                "description": "Extract based on surrounding fields"
            },
            {
                "strategy": "semantic",
                "description": "Use LLM to understand field semantically"
            }
        ]

        return suggestions


class AgentTools:
    """Tools for agent reasoning and orchestration."""

    @staticmethod
    def plan_extraction_strategy(
        document_type: str,
        ocr_quality: dict[str, Any],
        schema_fields: list[str]
    ) -> dict[str, Any]:
        """
        Plan the extraction strategy based on document and OCR quality.
        
        Returns:
            - primary_strategy: Main extraction approach
            - fallback_strategies: Alternatives if primary fails
            - confidence_thresholds: Minimum confidence for each field
            - priority_order: Order to extract fields for dependencies
        """
        quality_rating = ocr_quality.get("quality_rating", "low")
        
        strategy = {
            "primary_strategy": "regex_extraction" if quality_rating in ["high", "medium"] else "manual_review",
            "fallback_strategies": [],
            "confidence_thresholds": {},
            "priority_order": []
        }

        if quality_rating == "high":
            strategy["confidence_thresholds"] = {f: 0.75 for f in schema_fields}
            strategy["fallback_strategies"] = ["pattern_alternatives", "contextual"]
        elif quality_rating == "medium":
            strategy["confidence_thresholds"] = {f: 0.60 for f in schema_fields}
            strategy["fallback_strategies"] = ["lenient_patterns", "contextual", "manual_review"]
        else:
            strategy["confidence_thresholds"] = {f: 0.50 for f in schema_fields}
            strategy["fallback_strategies"] = ["manual_review"]

        # Dependency order (extract less dependent fields first)
        strategy["priority_order"] = ["currency", "invoice_number"] + [f for f in schema_fields if f not in ["currency", "invoice_number"]]

        return strategy
