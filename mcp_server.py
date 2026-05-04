#!/usr/bin/env python3
"""
MCP Server for OpenClaw Smart Router
By 妙趣AI (miaoquai.com)
"""

import asyncio
import json
import yaml
from pathlib import Path
from router import SmartRouter

# Load config
CONFIG_PATH = Path(__file__).parent / "config.yaml"

def load_config():
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH) as f:
            return yaml.safe_load(f)
    return {}

router = SmartRouter(str(CONFIG_PATH))

async def handle_request(request: dict) -> dict:
    """Handle MCP request."""
    method = request.get("method")
    params = request.get("params", {})
    
    if method == "tools/list":
        return {
            "tools": [
                {
                    "name": "analyze_task",
                    "description": "Analyze task complexity and recommend model tier",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "task": {"type": "string", "description": "Task description"},
                            "context": {"type": "object", "description": "Optional context data"}
                        },
                        "required": ["task"]
                    }
                },
                {
                    "name": "compare_costs",
                    "description": "Compare costs across model tiers",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "tokens": {"type": "integer", "description": "Estimated token count"}
                        },
                        "required": ["tokens"]
                    }
                },
                {
                    "name": "generate_report",
                    "description": "Generate cost savings report",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "days": {"type": "integer", "description": "Report period in days", "default": 7}
                        }
                    }
                }
            ]
        }
    
    elif method == "tools/call":
        tool_name = params.get("name")
        arguments = params.get("arguments", {})
        
        if tool_name == "analyze_task":
            result = router.route(
                arguments.get("task", ""),
                arguments.get("context")
            )
            return {"content": [{"type": "text", "text": json.dumps(result, indent=2)}]}
        
        elif tool_name == "compare_costs":
            comparison = router.compare_costs(arguments.get("tokens", 5000))
            return {"content": [{"type": "text", "text": json.dumps(comparison, indent=2)}]}
        
        elif tool_name == "generate_report":
            report = router.generate_report(arguments.get("days", 7))
            return {"content": [{"type": "text", "text": json.dumps(report, indent=2)}]}
        
        else:
            return {"error": f"Unknown tool: {tool_name}"}
    
    return {"error": f"Unknown method: {method}"}

async def main():
    """Run MCP server."""
    import sys
    
    # Simple stdin/stdout MCP protocol
    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break
            
            request = json.loads(line)
            response = await handle_request(request)
            print(json.dumps(response), flush=True)
            
        except Exception as e:
            print(json.dumps({"error": str(e)}), flush=True)

if __name__ == "__main__":
    asyncio.run(main())