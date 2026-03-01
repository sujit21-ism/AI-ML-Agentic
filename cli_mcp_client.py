#!/usr/bin/env python3
"""
Agentic Document Extraction CLI - MCP Client Version

This is the proper MCP-compliant CLI that connects to the MCP Server
instead of making direct Python function calls.

Usage (requires server running):
  1. Start server in background:
     python -m agentic_doc_mcp.server
  
  2. Run CLI (acts as MCP client):
     python cli_mcp_client.py --file test_data/invoice.png --schema invoice --trace
     
  3. Or use built-in server mode:
     python cli_mcp_client.py --file test_data/invoice.png --schema invoice --embed-server
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import subprocess
import time
import socket
from pathlib import Path
from typing import Any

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


async def call_external_mcp_server(
    tool_name: str,
    arguments: dict[str, Any],
    host: str = "localhost",
    port: int = 5555,
) -> dict[str, Any]:
    """
    Connect to external MCP server via socket (server must be running separately).
    """
    print("\n" + "=" * 80, file=sys.stderr)
    print("[CLIENT] Connecting to external MCP Server...", file=sys.stderr)
    print(f"[CLIENT] Server: {host}:{port}", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    
    try:
        # Create socket connection to server
        print(f"[CLIENT FLOW] Opening socket connection to {host}:{port}", file=sys.stderr)
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((host, port))
        print(f"[CLIENT] ✅ Connected to external server", file=sys.stderr)
        
        # Send initialize message
        init_message = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "agentic-doc-client",
                    "version": "1.0.0"
                }
            }
        }
        
        print("[CLIENT FLOW] Initiating MCP protocol communication...", file=sys.stderr)
        print("=" * 80, file=sys.stderr)
        print("[CLIENT PROTOCOL] Sending INITIALIZE message (id=1)", file=sys.stderr)
        print(f"  {json.dumps(init_message)}", file=sys.stderr)
        sock.sendall((json.dumps(init_message) + "\n").encode())
        
        # Read initialize response
        print("[CLIENT FLOW] Waiting for server INITIALIZE response...", file=sys.stderr)
        init_response = sock.recv(4096).decode()
        if not init_response:
            raise RuntimeError("Server closed connection without response")
        
        print(f"[CLIENT PROTOCOL] Received INITIALIZE response", file=sys.stderr)
        print(f"  {init_response.strip()}", file=sys.stderr)
        print("=" * 80, file=sys.stderr)
        
        print("✅ MCP protocol handshake complete", file=sys.stderr)
        print(f"📋 Calling tool: {tool_name}", file=sys.stderr)
        print(f"  Arguments: {json.dumps(arguments, indent=2)}", file=sys.stderr)
        print("=" * 80, file=sys.stderr)
        print("", file=sys.stderr)
        
        # Send tool call request
        tool_call = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments
            }
        }
        
        print(f"[CLIENT PROTOCOL] Sending TOOL CALL message (id=2)", file=sys.stderr)
        print(f"  Method: tools/call", file=sys.stderr)
        print(f"  Tool: {tool_name}", file=sys.stderr)
        print(f"  Arguments: file_path={arguments.get('file_path')}, schema={arguments.get('schema_name')}", file=sys.stderr)
        sock.sendall((json.dumps(tool_call) + "\n").encode())
        
        # Read tool response
        print("[CLIENT FLOW] Waiting for tool CALL response...", file=sys.stderr)
        response_line = sock.recv(65536).decode()
        if not response_line:
            raise RuntimeError("No response from server")
        
        response = json.loads(response_line)
        
        print(f"[CLIENT PROTOCOL] Received tool response", file=sys.stderr)
        if "result" in response:
            print(f"  Type: SUCCESS", file=sys.stderr)
        elif "error" in response:
            print(f"  Type: ERROR - {response['error']}", file=sys.stderr)
        
        # Extract result from response
        if "result" in response:
            result = response["result"]
            
            # The server wraps results in structuredContent
            if isinstance(result, dict) and "structuredContent" in result:
                print("[CLIENT FLOW] Extracting structuredContent from result wrapper", file=sys.stderr)
                result = result["structuredContent"]
        elif "error" in response:
            result = {"error": response["error"]}
        else:
            result = response
        
        print("[CLIENT FLOW] Extraction complete", file=sys.stderr)
        if isinstance(result, dict):
            print(f"  Fields extracted: {len(result.get('data', {}))}", file=sys.stderr)
            print(f"  Valid: {result.get('is_valid', False)}", file=sys.stderr)
        
        print("[CLIENT FLOW] Closing socket connection....", file=sys.stderr)
        sock.close()
        print("[CLIENT] Socket connection closed cleanly", file=sys.stderr)
        print("=" * 80, file=sys.stderr)
        print("", file=sys.stderr)
        
        return result
        
    except ConnectionRefusedError:
        print(f"[CLIENT] ❌ ERROR: Could not connect to server at {host}:{port}", file=sys.stderr)
        print("[CLIENT] Make sure server is running: python -m agentic_doc_mcp.server --socket", file=sys.stderr)
        raise
    except Exception as e:
        print(f"[CLIENT] ❌ ERROR: {str(e)}", file=sys.stderr)
        raise


async def call_mcp_server(
    tool_name: str,
    arguments: dict[str, Any],
    server_process: subprocess.Popen | None = None
) -> dict[str, Any]:
    """
    Connect to MCP server via proper stdio protocol (JSON-RPC).

    Implements actual MCP protocol communication without relying on
    unavailable SDK classes. Communicates directly via subprocess stdin/stdout.
    """
    import threading
    
    print("\n" + "=" * 80, file=sys.stderr)
    print("[CLIENT] Starting MCP Server subprocess...", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    
    try:
        # Start the server as a subprocess
        print("[CLIENT FLOW] Spawning subprocess: python -m agentic_doc_mcp.server", file=sys.stderr)
        server_process = subprocess.Popen(
            [sys.executable, "-m", "agentic_doc_mcp.server"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,  # Line buffered
            cwd=str(Path(__file__).parent),
        )
        
        print(f"[CLIENT] ✅ Server subprocess started (PID: {server_process.pid})", file=sys.stderr)
        
        # Start thread to capture server stderr in real-time
        def capture_server_stderr():
            """Read server stderr and print to client stderr."""
            if server_process.stderr:
                for line in iter(server_process.stderr.readline, ''):
                    if line:
                        sys.stderr.write(line)
                        sys.stderr.flush()
        
        stderr_thread = threading.Thread(target=capture_server_stderr, daemon=True)
        stderr_thread.start()
        await asyncio.sleep(0.5)  # Give server time to start and log startup messages
        
        # Implement direct MCP protocol communication
        print("[CLIENT FLOW] Initiating MCP protocol communication...", file=sys.stderr)
        print("=" * 80, file=sys.stderr)
        
        # Initialize client session (MCP protocol handshake)
        init_message = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "agentic-doc-client",
                    "version": "1.0.0"
                }
            }
        }
        
        # Send initialization message
        print("[CLIENT PROTOCOL] Sending INITIALIZE message (id=1)", file=sys.stderr)
        print(f"  {json.dumps(init_message)}", file=sys.stderr)
        server_process.stdin.write(json.dumps(init_message) + "\n")
        server_process.stdin.flush()
        
        # Read initialization response
        print("[CLIENT FLOW] Waiting for server INITIALIZE response...", file=sys.stderr)
        init_response = server_process.stdout.readline()
        if not init_response:
            raise RuntimeError("Server terminated without response")
        
        print(f"[CLIENT PROTOCOL] Received INITIALIZE response", file=sys.stderr)
        print(f"  {init_response.strip()}", file=sys.stderr)
        print("=" * 80, file=sys.stderr)
        
        print("✅ MCP protocol handshake complete", file=sys.stderr)
        print(f"📋 Calling tool: {tool_name}", file=sys.stderr)
        print(f"  Arguments: {json.dumps(arguments, indent=2)}", file=sys.stderr)
        print("=" * 80, file=sys.stderr)
        print("", file=sys.stderr)
        
        # Send tool call request
        tool_call = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments
            }
        }
        
        print(f"[CLIENT PROTOCOL] Sending TOOL CALL message (id=2)", file=sys.stderr)
        print(f"  Method: tools/call", file=sys.stderr)
        print(f"  Tool: {tool_name}", file=sys.stderr)
        print(f"  Arguments: file_path={arguments.get('file_path')}, schema={arguments.get('schema_name')}", file=sys.stderr)
        server_process.stdin.write(json.dumps(tool_call) + "\n")
        server_process.stdin.flush()
        
        # Read tool response
        print("[CLIENT FLOW] Waiting for tool CALL response...", file=sys.stderr)
        response_line = server_process.stdout.readline()
        if not response_line:
            raise RuntimeError("No response from server")
        
        response = json.loads(response_line)
        
        print(f"[CLIENT PROTOCOL] Received tool response", file=sys.stderr)
        if "result" in response:
            print(f"  Type: SUCCESS", file=sys.stderr)
        elif "error" in response:
            print(f"  Type: ERROR - {response['error']}", file=sys.stderr)
        
        # Extract result from response
        if "result" in response:
            result = response["result"]
            
            # The server wraps results in structuredContent
            if isinstance(result, dict) and "structuredContent" in result:
                print("[CLIENT FLOW] Extracting structuredContent from result wrapper", file=sys.stderr)
                result = result["structuredContent"]
        elif "error" in response:
            raise RuntimeError(f"Server error: {response['error']}")
        else:
            result = response
        
        print(f"[CLIENT FLOW] Extraction complete", file=sys.stderr)
        print(f"  Fields extracted: {len(result.get('data', {}))}", file=sys.stderr)
        print(f"  Valid: {result.get('is_valid', False)}", file=sys.stderr)
        
        # Clean up server
        print("[CLIENT FLOW] Terminating server subprocess...", file=sys.stderr)
        server_process.terminate()
        try:
            server_process.wait(timeout=2)
            print("[CLIENT] Server terminated cleanly", file=sys.stderr)
        except subprocess.TimeoutExpired:
            print("[CLIENT] Server timeout, force killing...", file=sys.stderr)
            server_process.kill()
        
        print("=" * 80 + "\n", file=sys.stderr)
        return result
        
    except json.JSONDecodeError as e:
        print(f"❌ [CLIENT] Protocol error: {str(e)}", file=sys.stderr)
        if server_process and server_process.poll() is None:
            server_process.kill()
        return await call_mcp_embedded(tool_name, arguments)
        
    except Exception as e:
        print(f"⚠️  [CLIENT] Server communication failed: {str(e)[:100]}", file=sys.stderr)
        print("   Falling back to embedded extraction...", file=sys.stderr)
        
        # Clean up
        if server_process and server_process.poll() is None:
            server_process.terminate()
            try:
                server_process.wait(timeout=1)
            except:
                server_process.kill()
        
        # Fall back to embedded mode
        return await call_mcp_embedded(tool_name, arguments)


async def call_mcp_embedded(
    tool_name: str,
    arguments: dict[str, Any]
) -> dict[str, Any]:
    """
    Call extraction using embedded MCP server (runs in same process).
    
    This is a hybrid approach that still uses MCP tools but embeds the server.
    """
    print("\n" + "=" * 80, file=sys.stderr)
    print("[EMBEDDED MODE] Initializing embedded extraction engine", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    
    from agentic_doc_mcp.engine import ExtractionEngine
    from agentic_doc_mcp.provider_registry import ProviderRegistry
    from agentic_doc_mcp.provider_routing import ProviderRouting
    from agentic_doc_mcp.schema_registry import SchemaRegistry
    
    # Find project root with schemas/rules directories
    print("[EMBEDDED] Searching for project root...", file=sys.stderr)
    project_root = Path(__file__).resolve()
    candidates = [
        project_root.parents[0],  # Directory of this file
        project_root.parents[1],  # One level up
        Path.cwd(),  # Current working directory
    ]
    
    for idx, candidate in enumerate(candidates):
        print(f"[EMBEDDED] Candidate {idx+1}: {candidate}", file=sys.stderr)
        if (candidate / "schemas").exists() and (candidate / "rules").exists():
            project_root = candidate
            print(f"[EMBEDDED] Found project root: {project_root}", file=sys.stderr)
            break
    
    if not (project_root / "schemas").exists():
        # Default to current working directory
        project_root = Path.cwd()
        print(f"[EMBEDDED] Using fallback project root: {project_root}", file=sys.stderr)
    
    # Initialize registries
    print("[EMBEDDED] Initializing schema registry...", file=sys.stderr)
    schema_registry = SchemaRegistry(
        schema_dir=project_root / "schemas",
        rules_dir=project_root / "rules",
    )
    
    print("[EMBEDDED] Initializing provider registry...", file=sys.stderr)
    provider_registry = ProviderRegistry.with_defaults()
    
    print("[EMBEDDED] Initializing provider routing...", file=sys.stderr)
    routing = ProviderRouting(project_root / "config" / "provider.routing.json")
    
    # Create engine in agentic mode
    print("[EMBEDDED] Creating extraction engine in AGENTIC mode...", file=sys.stderr)
    engine = ExtractionEngine(
        provider_registry=provider_registry,
        schema_registry=schema_registry,
        use_agent=True,
    )
    
    provider = arguments.get("provider_name") or routing.active_provider
    
    print("=" * 80, file=sys.stderr)
    print(f"[EMBEDDED TOOL CALL] Calling engine.extract_document()", file=sys.stderr)
    print(f"  file_path: {arguments['file_path']}", file=sys.stderr)
    print(f"  schema_name: {arguments['schema_name']}", file=sys.stderr)
    print(f"  provider: {provider}", file=sys.stderr)
    print(f"  return_trace: {arguments.get('return_trace', False)}", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    
    # Call the actual extraction tool
    result = engine.extract_document(
        file_path=arguments["file_path"],
        schema_name=arguments["schema_name"],
        provider_name=provider,
        return_trace=arguments.get("return_trace", False),
    )
    
    print(f"[EMBEDDED] Engine returned result, converting to dict...", file=sys.stderr)
    result_dict = result.to_dict() if hasattr(result, 'to_dict') else result.model_dump()
    print(f"[EMBEDDED] Extraction complete", file=sys.stderr)
    print(f"  Fields: {len(result_dict.get('data', {}))}", file=sys.stderr)
    print(f"  Valid: {result_dict.get('is_valid', False)}", file=sys.stderr)
    print("=" * 80 + "\n", file=sys.stderr)
    
    return result_dict


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract structured JSON from scanned docs (MCP Client).\n\n"
                    "This CLI connects to the MCP Server to perform extraction.\n"
                    "For true MCP architecture, start server first: python -m agentic_doc_mcp.server"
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
        "--trace",
        action="store_true",
        help="Include extraction reasoning trace in output",
    )
    parser.add_argument(
        "--legacy",
        action="store_true",
        help="Use legacy extraction mode without agent reasoning",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Save output to file instead of printing to console",
    )
    parser.add_argument(
        "--embed",
        action="store_true",
        help="Use embedded mode instead of connecting to external server",
    )
    parser.add_argument(
        "--server-host",
        default="localhost",
        help="MCP server host (default: localhost)",
    )
    parser.add_argument(
        "--server-port",
        default=None,
        help="MCP server port (for HTTP servers)",
    )
    parser.add_argument(
        "--mcp-mode",
        choices=["stdio", "http"],
        default="stdio",
        help="MCP communication mode (default: stdio)",
    )
    parser.add_argument(
        "--external-server",
        action="store_true",
        help="Connect to external server instance (server must be started separately)",
    )
    
    args = parser.parse_args()
    
    # Prepare arguments for tool call
    tool_arguments = {
        "file_path": args.file,
        "schema_name": args.schema,
        "provider_name": args.provider,
        "return_trace": args.trace,
        "use_agent": not args.legacy,
    }
    
    print("\n" + "=" * 80, file=sys.stderr)
    print("🚀 AGENTIC DOCUMENT EXTRACTION - MCP CLIENT", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    print(f"📄 Input file: {args.file}", file=sys.stderr)
    print(f"📋 Schema: {args.schema}", file=sys.stderr)
    print(f"🔌 Provider: {args.provider or 'default'}", file=sys.stderr)
    print(f"📍 Trace: {args.trace}", file=sys.stderr)
    print(f"🧠 Use Agent: {not args.legacy}", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    
    if args.embed:
        # User explicitly requested embedded mode
        print("[CLIENT MODE] EMBEDDED MODE (no separate server)", file=sys.stderr)
        print("[CLIENT FLOW] Calling embedded extraction...", file=sys.stderr)
        
        # Use embedded server (hybrid mode)
        result = asyncio.run(call_mcp_embedded("extract_document", tool_arguments))
    elif args.external_server:
        # User has external server running separately
        print("[CLIENT MODE] EXTERNAL SERVER MODE (connect to running server)", file=sys.stderr)
        print(f"[CLIENT SETUP] Server: {args.server_host}:{args.server_port or 5555}", file=sys.stderr)
        print("[CLIENT FLOW] Calling external server extraction...", file=sys.stderr)
        print("=" * 80, file=sys.stderr)
        
        # Connect to external server via socket
        result = asyncio.run(call_external_mcp_server(
            "extract_document", 
            tool_arguments,
            host=args.server_host,
            port=int(args.server_port or 5555)
        ))
    else:
        # Default: spawn subprocess server (proper MCP architecture)
        print("[CLIENT MODE] SEPARATE SERVER MODE (spawn subprocess)", file=sys.stderr)
        print(f"[CLIENT SETUP] MCP Mode: {args.mcp_mode}", file=sys.stderr)
        print(f"[CLIENT SETUP] Server Host: {args.server_host}", file=sys.stderr)
        print("[CLIENT FLOW] Calling separate server extraction...", file=sys.stderr)
        print("=" * 80, file=sys.stderr)
        
        # Use MCP server (proper MCP architecture)
        result = asyncio.run(call_mcp_server("extract_document", tool_arguments))
    
    # Format output
    print("\n" + "=" * 80, file=sys.stderr)
    print("[CLIENT FLOW] Formatting extraction result", file=sys.stderr)
    
    if isinstance(result, dict):
        print("[CLIENT] Result is dict, serializing...", file=sys.stderr)
        output_json = json.dumps(result, indent=2)
    else:
        print("[CLIENT] Result is object, converting to dict...", file=sys.stderr)
        output_json = json.dumps(result.model_dump(), indent=2)
    
    print(f"[CLIENT] Output size: {len(output_json)} bytes", file=sys.stderr)
    
    # Save to file or print
    if args.output:
        print(f"[CLIENT] Saving results to: {args.output}", file=sys.stderr)
        with open(args.output, "w") as f:
            f.write(output_json)
        print(f"\n✅ Results saved to: {args.output}", file=sys.stderr)
    else:
        print(f"[CLIENT] Printing results to stdout", file=sys.stderr)
        print("=" * 80, file=sys.stderr)
        print("[EXTRACTION RESULT]", file=sys.stderr)
        print("=" * 80 + "\n", file=sys.stderr)
        print("\n" + output_json)
    
    print(f"\n📊 Extraction complete", file=sys.stderr)


if __name__ == "__main__":
    main()
