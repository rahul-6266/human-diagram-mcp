"""Tests for human-diagram-mcp diagram generation and MCP server protocol."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from human_diagram_mcp.diagrams import generate_block_diagram, generate_sequence_diagram
from human_diagram_mcp.server import handle_request


class TestHumanDiagramMCP(unittest.TestCase):
    def test_block_diagram_quotes_special_labels_and_groups(self) -> None:
        out = generate_block_diagram(
            title="API Gateway Flow",
            blocks=[
                {"id": "client", "label": "Web App (React)"},
                {"id": "api", "label": "Auth Service", "group": "Backend"},
            ],
            connections=[{"from": "client", "to": "api", "label": "HTTPS POST"}],
        )
        self.assertIn('client["Web App (React)"]', out["mermaid"])
        self.assertIn("subgraph Backend", out["mermaid"])
        self.assertIn("──[HTTPS POST]──▶", out["ascii"])

    def test_sequence_diagram_generation(self) -> None:
        seq = generate_sequence_diagram(
            title="Login",
            participants=["User", "Auth API"],
            steps=[{"from": "User", "to": "Auth API", "message": "POST /login"}],
        )
        self.assertIn("sequenceDiagram", seq)
        self.assertIn("participant Auth_API as Auth API", seq)

    def test_mcp_initialize_and_tools_call(self) -> None:
        init_resp = handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "human-diagram-mcp")

        list_resp = handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        tool_names = [t["name"] for t in list_resp["result"]["tools"]]
        self.assertIn("generate_block_diagram", tool_names)

        call_resp = handle_request({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "generate_block_diagram",
                "arguments": {
                    "title": "Demo",
                    "blocks": [{"id": "a", "label": "A"}, {"id": "b", "label": "B"}],
                    "connections": [{"from": "a", "to": "b"}],
                },
            },
        })
        self.assertIn("```mermaid", call_resp["result"]["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()
