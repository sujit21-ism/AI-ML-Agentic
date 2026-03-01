"""
Tool registry for MCP protocol compliance.
Manages tool definitions, schemas, and execution.
"""

from __future__ import annotations

from typing import Any, Callable


class ToolSchema:
    """JSON Schema for tool inputs/outputs."""

    @staticmethod
    def analyze_document_schema() -> dict[str, Any]:
        return {
            "name": "analyze_document_structure",
            "description": "Analyze OCR quality and document structure from extraction results",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "ocr_text": {"type": "string", "description": "Full extracted OCR text"},
                    "blocks": {
                        "type": "array",
                        "description": "OCR text blocks with confidence scores"
                    }
                },
                "required": ["ocr_text"]
            }
        }

    @staticmethod
    def extract_field_schema() -> dict[str, Any]:
        return {
            "name": "extract_field_value",
            "description": "Extract a specific field from OCR text using regex patterns",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "field_name": {"type": "string", "description": "Field to extract (e.g., 'invoice_number')"},
                    "ocr_text": {"type": "string", "description": "OCR text to search"},
                    "patterns": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Regex patterns to try in order"
                    },
                    "field_type": {
                        "type": "string",
                        "enum": ["string", "number", "date"],
                        "description": "Expected field type"
                    }
                },
                "required": ["field_name", "ocr_text", "patterns"]
            }
        }

    @staticmethod
    def classify_document_schema() -> dict[str, Any]:
        return {
            "name": "classify_document_type",
            "description": "Auto-detect document type from content analysis",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "ocr_text": {"type": "string", "description": "Full OCR text of document"}
                },
                "required": ["ocr_text"]
            }
        }

    @staticmethod
    def validate_extraction_schema() -> dict[str, Any]:
        return {
            "name": "validate_extracted_fields",
            "description": "Validate extracted data for completeness and consistency",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "extracted_data": {
                        "type": "object",
                        "description": "Extracted field values"
                    },
                    "required_fields": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Required field names"
                    },
                    "field_types": {
                        "type": "object",
                        "description": "Type requirements per field"
                    }
                },
                "required": ["extracted_data", "required_fields"]
            }
        }

    @staticmethod
    def plan_extraction_schema() -> dict[str, Any]:
        return {
            "name": "plan_extraction_strategy",
            "description": "Plan extraction strategy based on document quality and type",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "document_type": {"type": "string", "description": "Detected document type"},
                    "ocr_quality": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "OCR quality rating"
                    },
                    "schema_fields": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Required fields to extract"
                    }
                },
                "required": ["document_type", "ocr_quality", "schema_fields"]
            }
        }


class ToolRegistry:
    """Registry of available extraction tools for MCP protocol."""

    def __init__(self):
        self.tools: dict[str, dict[str, Any]] = {}
        self._register_tools()

    def _register_tools(self) -> None:
        """Register all available tools."""
        self.tools = {
            "analyze_document_structure": ToolSchema.analyze_document_schema(),
            "extract_field_value": ToolSchema.extract_field_schema(),
            "classify_document_type": ToolSchema.classify_document_schema(),
            "validate_extracted_fields": ToolSchema.validate_extraction_schema(),
            "plan_extraction_strategy": ToolSchema.plan_extraction_schema(),
        }

    def list_tools(self) -> list[dict[str, Any]]:
        """Return all registered tools for MCP protocol."""
        return list(self.tools.values())

    def get_tool(self, name: str) -> dict[str, Any] | None:
        """Get a specific tool by name."""
        return self.tools.get(name)

    def execute_tool(
        self,
        tool_name: str,
        params: dict[str, Any],
        executor: Callable[[str, dict], Any]
    ) -> dict[str, Any]:
        """
        Execute a tool with given parameters.
        
        Args:
            tool_name: Name of tool to execute
            params: Input parameters matching tool schema
            executor: Function to execute the tool
            
        Returns:
            Tool execution result
        """
        tool = self.get_tool(tool_name)
        if not tool:
            return {
                "success": False,
                "error": f"Tool '{tool_name}' not found"
            }

        try:
            result = executor(tool_name, params)
            return {
                "success": True,
                "tool": tool_name,
                "result": result
            }
        except Exception as e:
            return {
                "success": False,
                "tool": tool_name,
                "error": str(e)
            }

    def validate_tool_input(
        self,
        tool_name: str,
        params: dict[str, Any]
    ) -> tuple[bool, str | None]:
        """
        Validate tool input parameters against schema.
        
        Returns:
            (is_valid, error_message)
        """
        tool = self.get_tool(tool_name)
        if not tool:
            return False, f"Tool '{tool_name}' not found"

        schema = tool.get("inputSchema", {})
        required = schema.get("required", [])
        
        # Check required fields
        missing = [f for f in required if f not in params]
        if missing:
            return False, f"Missing required parameters: {missing}"

        return True, None
