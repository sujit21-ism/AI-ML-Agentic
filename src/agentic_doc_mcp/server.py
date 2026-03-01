from __future__ import annotations

import os
import sys
import json
import socket
import argparse
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from agentic_doc_mcp.agent import ExtractionAgent
from agentic_doc_mcp.engine import ExtractionEngine
from agentic_doc_mcp.provider_registry import ProviderRegistry
from agentic_doc_mcp.provider_routing import ProviderRouting
from agentic_doc_mcp.schema_registry import SchemaRegistry
from agentic_doc_mcp.tool_registry import ToolRegistry
from agentic_doc_mcp.tools import AgentTools, DocumentTools


def _resolve_project_root() -> Path:
    env_root = os.getenv("DOC_MCP_HOME")
    if env_root:
        return Path(env_root).resolve()

    current = Path(__file__).resolve()
    candidates = [current.parents[2], Path.cwd()]
    for candidate in candidates:
        if (candidate / "schemas").exists() and (candidate / "rules").exists():
            return candidate
    return current.parents[2]


PROJECT_ROOT = _resolve_project_root()
SCHEMA_DIR = PROJECT_ROOT / "schemas"
RULES_DIR = PROJECT_ROOT / "rules"
ROUTING_CONFIG = PROJECT_ROOT / "config" / "provider.routing.json"

schema_registry = SchemaRegistry(schema_dir=SCHEMA_DIR, rules_dir=RULES_DIR)
provider_registry = ProviderRegistry.with_defaults()
routing = ProviderRouting(ROUTING_CONFIG)
engine = ExtractionEngine(
    provider_registry=provider_registry,
    schema_registry=schema_registry,
    use_agent=True,
)

# Initialize tool registry
tool_registry = ToolRegistry()
document_tools = DocumentTools()
agent_tools = AgentTools()

mcp = FastMCP("agentic-doc-extractor")


@mcp.tool()
def list_schemas() -> list[str]:
    """List available target schemas."""
    import sys
    schemas = schema_registry.list_schemas()
    print(f"[SERVER PROTOCOL] tools/call: list_schemas → {schemas}", file=sys.stderr)
    sys.stderr.flush()
    return schemas


@mcp.tool()
def list_providers() -> list[str]:
    """List available OCR providers."""
    import sys
    providers = provider_registry.list_providers()
    print(f"[SERVER PROTOCOL] tools/call: list_providers → {len(providers)} providers", file=sys.stderr)
    sys.stderr.flush()
    return providers


@mcp.tool()
def list_extraction_tools() -> list[dict[str, Any]]:
    """List all available extraction tools compatible with MCP protocol."""
    import sys
    tools = tool_registry.list_tools()
    print(f"[SERVER PROTOCOL] tools/call: list_extraction_tools → {len(tools)} tools", file=sys.stderr)
    sys.stderr.flush()
    return tools


@mcp.tool()
def get_runtime_config() -> dict[str, str]:
    """Return runtime configuration values used by the server."""
    import sys
    config = {
        "project_root": str(PROJECT_ROOT),
        "active_provider": routing.active_provider,
        "routing_config": str(ROUTING_CONFIG),
        "agent_enabled": "true",
    }
    print(f"[SERVER PROTOCOL] tools/call: get_runtime_config → config returned", file=sys.stderr)
    sys.stderr.flush()
    return config


@mcp.tool()
def get_schema(schema_name: str) -> dict[str, Any]:
    """Return JSON schema used for extraction validation."""
    import sys
    print(f"[SERVER PROTOCOL] tools/call: get_schema({schema_name})", file=sys.stderr)
    schema = schema_registry.get_schema(schema_name)
    print(f"[SERVER PROTOCOL] schema retrieved with {len(schema.get('properties', {}))} properties", file=sys.stderr)
    sys.stderr.flush()
    return schema


@mcp.tool()
def extract_document(
    file_path: str,
    schema_name: str = "invoice",
    provider: str | None = None,
    use_agent: bool = True,
    return_trace: bool = False,
) -> dict[str, Any]:
    """
    Extract structured JSON from scanned PDFs or images with optional agentic reasoning.

    Args:
      file_path: Absolute or relative path to input document.
      schema_name: Schema key from /schemas (without .schema.json).
      provider: OCR provider key. If omitted, use config `active_provider`.
      use_agent: Use agentic extraction with reasoning (default: True).
      return_trace: Include extraction reasoning trace in output (default: False).
    """
    import sys
    
    print("\n" + "=" * 80, file=sys.stderr)
    print("[SERVER TOOL CALLED] extract_document", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    print(f"  📄 file_path: {file_path}", file=sys.stderr)
    print(f"  📋 schema_name: {schema_name}", file=sys.stderr)
    print(f"  🔌 provider: {provider or routing.active_provider}", file=sys.stderr)
    print(f"  🧠 use_agent: {use_agent}", file=sys.stderr)
    print(f"  📍 return_trace: {return_trace}", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    sys.stderr.flush()
    
    selected_provider = provider or routing.active_provider
    
    print(f"[FLOW] Calling engine.extract_document()...", file=sys.stderr)
    sys.stderr.flush()
    
    result = engine.extract_document(
        file_path=file_path,
        schema_name=schema_name,
        provider_name=selected_provider,
        return_trace=return_trace,
    )
    
    print(f"[FLOW] Engine returned result", file=sys.stderr)
    if hasattr(result, 'model_dump'):
        print(f"[FLOW] Converting result to dict using model_dump()", file=sys.stderr)
        result_dict = result.model_dump()
    elif hasattr(result, 'to_dict'):
        print(f"[FLOW] Converting result to dict using to_dict()", file=sys.stderr)
        result_dict = result.to_dict()
    else:
        print(f"[FLOW] Result is already dict", file=sys.stderr)
        result_dict = result
    
    print(f"[TOOL RESULT] Extracted {len(result_dict.get('data', {}))} fields", file=sys.stderr)
    print(f"[TOOL RESULT] is_valid: {result_dict.get('is_valid', False)}", file=sys.stderr)
    print("[SERVER] extract_document tool completed ✅", file=sys.stderr)
    print("=" * 80 + "\n", file=sys.stderr)
    sys.stderr.flush()
    
    return result_dict


@mcp.tool()
def analyze_document(ocr_text: str) -> dict[str, Any]:
    """
    Analyze document structure and OCR quality without extraction.
    
    Args:
      ocr_text: Full text extracted from document via OCR.
      
    Returns:
      Document analysis including quality rating and recommendations.
    """
    import sys
    from agentic_doc_mcp.models import OCRResult
    
    print("\n[SERVER TOOL CALLED] analyze_document", file=sys.stderr)
    print(f"  📄 ocr_text length: {len(ocr_text)} chars", file=sys.stderr)
    sys.stderr.flush()
    
    ocr_result = OCRResult(full_text=ocr_text, blocks=[])
    result = document_tools.analyze_ocr_quality(ocr_result)
    
    print(f"[TOOL RESULT] Analysis complete", file=sys.stderr)
    print("[SERVER] analyze_document tool completed ✅", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    sys.stderr.flush()
    return result


@mcp.tool()
def classify_document(ocr_text: str) -> dict[str, Any]:
    """
    Auto-detect document type from OCR content.
    
    Args:
      ocr_text: Full text extracted from document via OCR.
      
    Returns:
      Document type classification with confidence and indicators.
    """
    import sys
    
    print("\n[SERVER TOOL CALLED] classify_document", file=sys.stderr)
    print(f"  📄 ocr_text length: {len(ocr_text)} chars", file=sys.stderr)
    sys.stderr.flush()
    
    result = document_tools.classify_document_type(ocr_text)
    
    print(f"[TOOL RESULT] Classification complete: {result.get('type', 'unknown')}", file=sys.stderr)
    print("[SERVER] classify_document tool completed ✅", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    sys.stderr.flush()
    return result


@mcp.tool()
def plan_extraction(
    document_type: str,
    ocr_quality_rating: str,
    schema_name: str,
) -> dict[str, Any]:
    """
    Plan optimal extraction strategy based on document and quality.
    
    Args:
      document_type: Detected or declared document type.
      ocr_quality_rating: OCR quality rating ("low", "medium", "high").
      schema_name: Target schema name for required fields.
      
    Returns:
      Recommended extraction strategy with fallbacks and thresholds.
    """
    import sys
    
    print("\n[SERVER TOOL CALLED] plan_extraction", file=sys.stderr)
    print(f"  📄 document_type: {document_type}", file=sys.stderr)
    print(f"  🔍 ocr_quality_rating: {ocr_quality_rating}", file=sys.stderr)
    print(f"  📋 schema_name: {schema_name}", file=sys.stderr)
    sys.stderr.flush()
    
    schema = schema_registry.get_schema(schema_name)
    schema_fields = schema.get("required", [])
    
    ocr_quality = {
        "quality_rating": ocr_quality_rating,
        "average_confidence": 0.85 if ocr_quality_rating == "high" else 0.70
    }
    
    result = agent_tools.plan_extraction_strategy(
        document_type,
        ocr_quality,
        schema_fields
    )
    
    print(f"[TOOL RESULT] Extraction plan created with {len(result.get('fallback_strategies', []))} fallback strategies", file=sys.stderr)
    print("[SERVER] plan_extraction tool completed ✅", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    sys.stderr.flush()
    return result


def run_socket_server(port: int = 5555):
    """Run MCP server in socket mode for external client connections."""
    print("=" * 80, file=sys.stderr)
    print("🚀 MCP AGENTIC DOCUMENT EXTRACTOR SERVER STARTING (SOCKET MODE)", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    print(f"📁 Project Root: {PROJECT_ROOT}", file=sys.stderr)
    print(f"🔌 Active OCR Provider: {routing.active_provider}", file=sys.stderr)
    print(f"📋 Available Schemas: {', '.join(schema_registry.list_schemas())}", file=sys.stderr)
    print(f"🛠️  Available Providers: {', '.join(provider_registry.list_providers())}", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    print(f"🔗 Socket Mode: Listening on port {port}...", file=sys.stderr)
    print("[SERVER PROTOCOL] Accepting MCP protocol connections on socket", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    sys.stderr.flush()
    
    # Create socket server
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind(("localhost", port))
    server_socket.listen(1)
    
    print(f"📡 Server listening on localhost:{port}", file=sys.stderr)
    sys.stderr.flush()
    
    try:
        while True:
            print("[SERVER PROTOCOL] Waiting for client connection...", file=sys.stderr)
            sys.stderr.flush()
            
            client_socket, client_address = server_socket.accept()
            print(f"[SERVER] ✅ Client connected from {client_address}", file=sys.stderr)
            sys.stderr.flush()
            
            try:
                # Handle MCP protocol on socket
                while True:
                    # Read message from client
                    data = client_socket.recv(65536)
                    if not data:
                        break
                    
                    message_str = data.decode()
                    print(f"[SERVER PROTOCOL] Received message: {message_str.strip()}", file=sys.stderr)
                    sys.stderr.flush()
                    
                    # Parse and handle the message
                    try:
                        message = json.loads(message_str)
                        
                        # Handle initialize request
                        if message.get("method") == "initialize":
                            response = {
                                "jsonrpc": "2.0",
                                "id": message.get("id"),
                                "result": {
                                    "protocolVersion": "2024-11-05",
                                    "capabilities": {
                                        "experimental": {},
                                        "prompts": {"listChanged": False},
                                        "resources": {"subscribe": False, "listChanged": False},
                                        "tools": {"listChanged": False}
                                    },
                                    "serverInfo": {
                                        "name": "agentic-doc-extractor",
                                        "version": "1.26.0"
                                    }
                                }
                            }
                            client_socket.sendall((json.dumps(response) + "\n").encode())
                            print("[SERVER PROTOCOL] Sent INITIALIZE response", file=sys.stderr)
                            sys.stderr.flush()
                        
                        # Handle tool call
                        elif message.get("method") == "tools/call":
                            tool_params = message.get("params", {})
                            tool_name = tool_params.get("name")
                            tool_args = tool_params.get("arguments", {})
                            
                            print(f"[SERVER PROTOCOL] Tool call: {tool_name}", file=sys.stderr)
                            sys.stderr.flush()
                            
                            # Call the appropriate tool function
                            try:
                                if tool_name == "extract_document":
                                    result = extract_document(
                                        file_path=tool_args.get("file_path"),
                                        schema_name=tool_args.get("schema_name", "invoice"),
                                        provider=tool_args.get("provider"),
                                        use_agent=tool_args.get("use_agent", True),
                                        return_trace=tool_args.get("return_trace", False)
                                    )
                                elif tool_name == "list_schemas":
                                    result = list_schemas()
                                elif tool_name == "list_providers":
                                    result = list_providers()
                                elif tool_name == "list_extraction_tools":
                                    result = list_extraction_tools()
                                elif tool_name == "get_runtime_config":
                                    result = get_runtime_config()
                                elif tool_name == "get_schema":
                                    result = get_schema(
                                        schema_name=tool_args.get("schema_name")
                                    )
                                elif tool_name == "analyze_document":
                                    result = analyze_document(
                                        ocr_text=tool_args.get("ocr_text")
                                    )
                                elif tool_name == "classify_document":
                                    result = classify_document(
                                        ocr_text=tool_args.get("ocr_text")
                                    )
                                elif tool_name == "plan_extraction":
                                    result = plan_extraction(
                                        document_type=tool_args.get("document_type"),
                                        ocr_quality_rating=tool_args.get("ocr_quality_rating"),
                                        schema_name=tool_args.get("schema_name")
                                    )
                                else:
                                    result = {"error": f"Unknown tool: {tool_name}"}
                                
                                print(f"[SERVER PROTOCOL] Tool {tool_name} executed successfully", file=sys.stderr)
                                sys.stderr.flush()
                                
                            except Exception as e:
                                print(f"[SERVER] ❌ Error executing tool {tool_name}: {str(e)}", file=sys.stderr)
                                sys.stderr.flush()
                                result = {"error": f"Tool execution failed: {str(e)}"}
                            
                            # Wrap result in tool response format
                            response = {
                                "jsonrpc": "2.0",
                                "id": message.get("id"),
                                "result": {
                                    "structuredContent": result
                                }
                            }
                            client_socket.sendall((json.dumps(response) + "\n").encode())
                            print(f"[SERVER PROTOCOL] Tool response sent", file=sys.stderr)
                            sys.stderr.flush()
                    
                    except json.JSONDecodeError as e:
                        print(f"[SERVER] ❌ JSON decode error: {e}", file=sys.stderr)
                        sys.stderr.flush()
                        
            finally:
                client_socket.close()
                print("[SERVER] Client disconnected", file=sys.stderr)
                sys.stderr.flush()
    
    except KeyboardInterrupt:
        print("[SERVER] Keyboard interrupt, shutting down...", file=sys.stderr)
    finally:
        server_socket.close()
        print("[SERVER] Server socket closed", file=sys.stderr)


if __name__ == "__main__":
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description="MCP Agentic Document Extractor Server")
    parser.add_argument(
        "--socket",
        action="store_true",
        help="Run in socket mode (listen on TCP port) instead of stdio mode",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=5555,
        help="TCP port for socket mode (default: 5555)",
    )
    
    args = parser.parse_args()
    
    if args.socket:
        # Socket mode for external client connections
        run_socket_server(port=args.port)
    else:
        # Stdio mode (default) - for subprocess communication
        print("=" * 80, file=sys.stderr)
        print("🚀 MCP AGENTIC DOCUMENT EXTRACTOR SERVER STARTING", file=sys.stderr)
        print("=" * 80, file=sys.stderr)
        print(f"📁 Project Root: {PROJECT_ROOT}", file=sys.stderr)
        print(f"🔌 Active OCR Provider: {routing.active_provider}", file=sys.stderr)
        print(f"📋 Available Schemas: {', '.join(schema_registry.list_schemas())}", file=sys.stderr)
        print(f"🛠️  Available Providers: {', '.join(provider_registry.list_providers())}", file=sys.stderr)
        print("=" * 80, file=sys.stderr)
        print("✅ Server initialized and ready", file=sys.stderr)
        print("📡 Listening for MCP client connections on stdio...", file=sys.stderr)
        print("[SERVER PROTOCOL] Waiting for MCP initialize handshake...", file=sys.stderr)
        print("=" * 80, file=sys.stderr)
        sys.stderr.flush()
        
        # Wrap mcp.run() with logging
        print("[FLOW] Starting FastMCP server...", file=sys.stderr)
        print("[SERVER PROTOCOL] Accepting MCP protocol messages on stdio", file=sys.stderr)
        sys.stderr.flush()
        
        mcp.run()
