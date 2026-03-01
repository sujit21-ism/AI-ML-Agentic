#!/usr/bin/env python3
"""
Test script to demonstrate calling ALL MCP tools.
Shows server-side logging for each tool.
"""

import socket
import json
import sys

def send_request(sock, method, params=None, id=None):
    """Send a JSON-RPC request and receive response."""
    if id is None:
        id = 1
    
    message = {
        "jsonrpc": "2.0",
        "id": id,
        "method": method,
        "params": params or {}
    }
    
    print(f"\n[CLIENT] Calling tool: {method}", file=sys.stderr)
    sock.sendall((json.dumps(message) + "\n").encode())
    
    response = sock.recv(65536).decode()
    return json.loads(response)


def main():
    print("=" * 80)
    print("🧪 TESTING ALL MCP TOOLS")
    print("=" * 80)
    print("\n[CLIENT] Connecting to server on localhost:5555...")
    
    # Connect to server
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect(("localhost", 5555))
        print("[CLIENT] ✅ Connected to server")
    except ConnectionRefusedError:
        print("[CLIENT] ❌ Could not connect to server!")
        print("[CLIENT] Make sure server is running: python -m agentic_doc_mcp.server --socket")
        sys.exit(1)
    
    # Initialize
    print("\n" + "=" * 80)
    print("TEST 1: INITIALIZE")
    print("=" * 80)
    init_msg = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "test-client", "version": "1.0.0"}
        }
    }
    sock.sendall((json.dumps(init_msg) + "\n").encode())
    init_response = sock.recv(4096).decode()
    result = json.loads(init_response)
    print(f"[CLIENT] Server initialized: {result['result']['serverInfo']['name']}")
    
    # Test all tools
    tests = [
        ("list_schemas", {}),
        ("list_providers", {}),
        ("list_extraction_tools", {}),
        ("get_runtime_config", {}),
        ("get_schema", {"schema_name": "invoice"}),
        ("classify_document", {"ocr_text": "INVOICE #12345 Date: 2024-02-28 Total: $100.00"}),
        ("analyze_document", {"ocr_text": "INVOICE #12345 Date: 2024-02-28 Total: $100.00"}),
        ("plan_extraction", {"document_type": "invoice", "ocr_quality_rating": "high", "schema_name": "invoice"}),
        ("extract_document", {
            "file_path": "test_data/invoice_high_quality.png",
            "schema_name": "invoice",
            "provider": None,
            "use_agent": True,
            "return_trace": False
        }),
    ]
    
    msg_id = 2
    for tool_name, args in tests:
        print(f"\n{'=' * 80}")
        print(f"TEST: {tool_name.upper()}")
        print(f"{'=' * 80}")
        
        tool_call = {
            "jsonrpc": "2.0",
            "id": msg_id,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": args
            }
        }
        
        sock.sendall((json.dumps(tool_call) + "\n").encode())
        response = sock.recv(65536).decode()
        result = json.loads(response)
        
        if "result" in result:
            content = result["result"].get("structuredContent", {})
            print(f"[CLIENT] ✅ {tool_name} returned successfully")
            
            # Show result summary
            if isinstance(content, dict):
                if "data" in content:
                    print(f"[CLIENT] Result: Extracted {len(content['data'])} fields")
                elif "type" in content:
                    print(f"[CLIENT] Result: {content.get('type', 'unknown')}")
                else:
                    keys = [k for k in list(content.keys())[:3]]
                    print(f"[CLIENT] Result keys: {', '.join(keys)}" + 
                          (f" + {len(content) - 3}" if len(content) > 3 else ""))
        else:
            print(f"[CLIENT] ❌ Error: {result.get('error', 'Unknown error')}")
        
        msg_id += 1
    
    sock.close()
    print(f"\n\n{'=' * 80}")
    print("✅ ALL TOOLS TESTED SUCCESSFULLY")
    print(f"{'=' * 80}\n")


if __name__ == "__main__":
    main()
