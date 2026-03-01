#!/usr/bin/env python3
"""
Intelligent Agentic Client - Automatically orchestrates MCP tool calls.

This client has its own AI logic to:
1. Analyze the document
2. Classify the document type
3. Plan the extraction strategy
4. Execute the extraction
5. Return structured JSON

Usage:
  python intelligent_client.py --file invoice.png --schema invoice
"""

import argparse
import asyncio
import json
import socket
import sys
from pathlib import Path
from typing import Any


class IntelligentAgentClient:
    """Intelligent client that orchestrates MCP tool calls automatically."""
    
    def __init__(self, host: str = "localhost", port: int = 5555):
        self.host = host
        self.port = port
        self.sock = None
        self.msg_id = 1
        
    def connect(self):
        """Connect to MCP server."""
        print(f"\n[AGENT] Connecting to MCP server at {self.host}:{self.port}...", file=sys.stderr)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.sock.connect((self.host, self.port))
            print(f"[AGENT] ✅ Connected to server", file=sys.stderr)
        except ConnectionRefusedError:
            print(f"[AGENT] ❌ Could not connect to server", file=sys.stderr)
            print(f"[AGENT] Make sure server is running: python -m agentic_doc_mcp.server --socket", file=sys.stderr)
            raise
    
    def _send_tool_call(self, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """Send a tool call to the server and get response."""
        print(f"\n[AGENT STEP] Calling tool: {tool_name}", file=sys.stderr)
        
        tool_call = {
            "jsonrpc": "2.0",
            "id": self.msg_id,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments
            }
        }
        
        self.msg_id += 1
        
        # Send request
        self.sock.sendall((json.dumps(tool_call) + "\n").encode())
        
        # Receive response
        response_str = self.sock.recv(65536).decode()
        response = json.loads(response_str)
        
        if "result" in response:
            result = response["result"]
            if isinstance(result, dict) and "structuredContent" in result:
                return result["structuredContent"]
            return result
        else:
            raise RuntimeError(f"Tool error: {response.get('error', 'Unknown error')}")
    
    def initialize(self):
        """Initialize MCP protocol handshake."""
        print(f"\n[AGENT] Initializing MCP protocol...", file=sys.stderr)
        
        init_message = {
            "jsonrpc": "2.0",
            "id": self.msg_id,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "intelligent-agentic-client",
                    "version": "1.0.0"
                }
            }
        }
        
        self.msg_id += 1
        
        self.sock.sendall((json.dumps(init_message) + "\n").encode())
        init_response = self.sock.recv(4096).decode()
        result = json.loads(init_response)
        
        if "result" in result:
            print(f"[AGENT] ✅ MCP initialized", file=sys.stderr)
            print(f"[AGENT] Server: {result['result']['serverInfo']['name']}", file=sys.stderr)
        else:
            raise RuntimeError("Failed to initialize MCP")
    
    def extract_document_intelligently(
        self, 
        file_path: str, 
        schema_name: str,
        provider: str | None = None
    ) -> dict[str, Any]:
        """
        Intelligently extract document:
        1. Analyze document
        2. Classify document type
        3. Plan extraction strategy
        4. Execute extraction
        """
        
        print("\n" + "=" * 80, file=sys.stderr)
        print("🧠 INTELLIGENT AGENTIC EXTRACTION FLOW", file=sys.stderr)
        print("=" * 80, file=sys.stderr)
        
        # Step 1: Extract raw text first (we need OCR to analyze)
        print("\n[AGENT FLOW] Step 1: Performing OCR to get raw text...", file=sys.stderr)
        try:
            # First, do the extraction to get OCR text
            initial_result = self._send_tool_call("extract_document", {
                "file_path": file_path,
                "schema_name": schema_name,
                "provider": provider,
                "use_agent": False,  # Just raw extraction first
                "return_trace": False
            })
            
            ocr_text = initial_result.get("ocr_metadata", {}).get("full_text", "")
            if not ocr_text and initial_result.get("data"):
                # If we have extracted data, we have OCR text
                ocr_text = str(initial_result.get("data", {}))
        except Exception as e:
            print(f"[AGENT] ⚠️  Could not extract initial OCR text: {e}", file=sys.stderr)
            ocr_text = ""
        
        # Step 2: Analyze document quality
        print("\n[AGENT FLOW] Step 2: Analyzing document quality...", file=sys.stderr)
        try:
            analysis = self._send_tool_call("analyze_document", {
                "ocr_text": ocr_text or f"Processing {file_path}"
            })
            
            quality_rating = analysis.get("quality_rating", "medium")
            print(f"[AGENT RESULT] Quality: {quality_rating}", file=sys.stderr)
            print(f"[AGENT RESULT] Details: {analysis.get('recommendation', '')}", file=sys.stderr)
        except Exception as e:
            print(f"[AGENT] ⚠️  Could not analyze document: {e}", file=sys.stderr)
            quality_rating = "medium"
            analysis = {}
        
        # Step 3: Classify document type
        print("\n[AGENT FLOW] Step 3: Classifying document type...", file=sys.stderr)
        try:
            classification = self._send_tool_call("classify_document", {
                "ocr_text": ocr_text or f"Processing {file_path}"
            })
            
            doc_type = classification.get("type", schema_name)
            confidence = classification.get("confidence", 0.0)
            print(f"[AGENT RESULT] Type: {doc_type}", file=sys.stderr)
            print(f"[AGENT RESULT] Confidence: {confidence:.1%}", file=sys.stderr)
        except Exception as e:
            print(f"[AGENT] ⚠️  Could not classify document: {e}", file=sys.stderr)
            doc_type = schema_name
            classification = {}
        
        # Step 4: Plan extraction strategy
        print("\n[AGENT FLOW] Step 4: Planning extraction strategy...", file=sys.stderr)
        try:
            plan = self._send_tool_call("plan_extraction", {
                "document_type": doc_type,
                "ocr_quality_rating": quality_rating,
                "schema_name": schema_name
            })
            
            primary_strategy = plan.get("primary_strategy", "regex_extraction")
            fallbacks = plan.get("fallback_strategies", [])
            print(f"[AGENT RESULT] Primary strategy: {primary_strategy}", file=sys.stderr)
            print(f"[AGENT RESULT] Fallback strategies: {', '.join(fallbacks)}", file=sys.stderr)
            print(f"[AGENT RESULT] Confidence thresholds: {plan.get('confidence_thresholds', {})}", file=sys.stderr)
        except Exception as e:
            print(f"[AGENT] ⚠️  Could not plan extraction: {e}", file=sys.stderr)
            plan = {}
        
        # Step 5: Execute extraction with strategy
        print("\n[AGENT FLOW] Step 5: Executing extraction with strategy...", file=sys.stderr)
        try:
            extraction_result = self._send_tool_call("extract_document", {
                "file_path": file_path,
                "schema_name": schema_name,
                "provider": provider,
                "use_agent": True,  # Use full agentic extraction
                "return_trace": True  # Include reasoning trace
            })
            
            field_count = len(extraction_result.get("data", {}))
            is_valid = extraction_result.get("is_valid", False)
            print(f"[AGENT RESULT] Extracted {field_count} fields", file=sys.stderr)
            print(f"[AGENT RESULT] Valid: {is_valid}", file=sys.stderr)
            
            if not is_valid:
                errors = extraction_result.get("validation_errors", [])
                if errors:
                    print(f"[AGENT RESULT] Validation errors:", file=sys.stderr)
                    for error in errors[:3]:
                        print(f"  - {error}", file=sys.stderr)
        except Exception as e:
            print(f"[AGENT] ❌ Extraction failed: {e}", file=sys.stderr)
            raise
        
        # Build summary
        print("\n" + "=" * 80, file=sys.stderr)
        print("📊 EXTRACTION SUMMARY", file=sys.stderr)
        print("=" * 80, file=sys.stderr)
        print(f"[AGENT] Document Quality: {quality_rating}", file=sys.stderr)
        print(f"[AGENT] Document Type: {doc_type} (confidence: {confidence:.1%})", file=sys.stderr)
        print(f"[AGENT] Extraction Strategy: {primary_strategy}", file=sys.stderr)
        print(f"[AGENT] Fields Extracted: {field_count}/{len(plan.get('confidence_thresholds', {}))}", file=sys.stderr)
        print(f"[AGENT] Validation: {'✅ VALID' if is_valid else '⚠️  INVALID'}", file=sys.stderr)
        print("=" * 80, file=sys.stderr)
        
        return extraction_result
    
    def close(self):
        """Close connection."""
        if self.sock:
            self.sock.close()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Intelligent Agentic Client - Auto-orchestrates document extraction.\n\n"
                    "This client intelligently analyzes, classifies, and extracts documents\n"
                    "by orchestrating multiple MCP tools automatically.",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--file", 
        required=True, 
        help="Path to input PDF/image document"
    )
    parser.add_argument(
        "--schema", 
        default="invoice", 
        help="Target schema (invoice, id_card, etc.) - default: invoice"
    )
    parser.add_argument(
        "--provider",
        default=None,
        help="OCR provider (tesseract, google_document_ai, etc.). If omitted, uses config default."
    )
    parser.add_argument(
        "--server-host",
        default="localhost",
        help="MCP server host - default: localhost"
    )
    parser.add_argument(
        "--server-port",
        type=int,
        default=5555,
        help="MCP server port - default: 5555"
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Save output to file instead of printing to console"
    )
    
    args = parser.parse_args()
    
    try:
        # Create intelligent client
        client = IntelligentAgentClient(host=args.server_host, port=args.server_port)
        
        # Connect to server
        client.connect()
        
        # Initialize protocol
        client.initialize()
        
        # Run intelligent extraction
        result = client.extract_document_intelligently(
            file_path=args.file,
            schema_name=args.schema,
            provider=args.provider
        )
        
        # Format output
        output_json = json.dumps(result, indent=2)
        
        if args.output:
            print(f"\n[CLIENT] Saving results to: {args.output}", file=sys.stderr)
            with open(args.output, "w") as f:
                f.write(output_json)
            print(f"✅ Results saved", file=sys.stderr)
        else:
            print("\n" + "=" * 80)
            print("📄 EXTRACTION RESULT")
            print("=" * 80 + "\n")
            print(output_json)
        
        client.close()
        print(f"\n✅ Intelligence extraction complete\n", file=sys.stderr)
        
    except KeyboardInterrupt:
        print("\n[CLIENT] Interrupted by user", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\n[CLIENT] ❌ Error: {str(e)}\n", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
