"""Zero-dependency MCP (Model Context Protocol) JSON-RPC 2.0 stdio server."""

from __future__ import annotations

import json
import sys
from typing import Any

from human_diagram_mcp import __version__
from human_diagram_mcp.diagrams import generate_block_diagram, generate_sequence_diagram

TOOLS: list[dict[str, Any]] = [
    {
        "name": "generate_block_diagram",
        "description": (
            "Generate a clean, humanized Mermaid flowchart AND/OR Unicode ASCII box diagram "
            "with grouped subgraphs and properly quoted labels."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Diagram title"},
                "direction": {"type": "string", "enum": ["LR", "TD", "TB", "RL"], "default": "LR"},
                "style": {"type": "string", "enum": ["both", "mermaid", "ascii"], "default": "both"},
                "blocks": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "label": {"type": "string"},
                            "group": {"type": "string"},
                        },
                        "required": ["id"],
                    },
                },
                "connections": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "from": {"type": "string"},
                            "to": {"type": "string"},
                            "label": {"type": "string"},
                        },
                        "required": ["from", "to"],
                    },
                },
            },
            "required": ["title", "blocks", "connections"],
        },
    },
    {
        "name": "generate_sequence_diagram",
        "description": "Generate a clean Mermaid sequenceDiagram with safe participant aliases.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "participants": {"type": "array", "items": {"type": "string"}},
                "steps": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "from": {"type": "string"},
                            "to": {"type": "string"},
                            "message": {"type": "string"},
                            "async": {"type": "string"},
                        },
                        "required": ["from", "to", "message"],
                    },
                },
            },
            "required": ["title", "participants", "steps"],
        },
    },
]


def handle_request(req: dict[str, Any]) -> dict[str, Any] | None:
    """Handle a single JSON-RPC 2.0 MCP request."""
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params") or {}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "human-diagram-mcp", "version": __version__},
            },
        }

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}

    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        if name == "generate_block_diagram":
            out = generate_block_diagram(
                title=args.get("title", "Architecture Diagram"),
                blocks=args.get("blocks", []),
                connections=args.get("connections", []),
                direction=args.get("direction", "LR"),
                style=args.get("style", "both"),
            )
            text = ""
            if "mermaid" in out:
                text += f"```mermaid\n{out['mermaid']}\n```\n\n"
            if "ascii" in out:
                text += f"```text\n{out['ascii']}\n```"
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": text.strip()}]},
            }

        if name == "generate_sequence_diagram":
            mermaid_seq = generate_sequence_diagram(
                title=args.get("title", "Sequence Diagram"),
                participants=args.get("participants", []),
                steps=args.get("steps", []),
            )
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": f"```mermaid\n{mermaid_seq}\n```"}]},
            }

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Unknown tool: {name}"},
        }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main() -> int:
    """Run stdio JSON-RPC loop."""
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    return 0
