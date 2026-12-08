# human-diagram-mcp

**Zero-dependency MCP (Model Context Protocol) AI plugin for Claude, ChatGPT, and Cursor that generates clean, humanized Mermaid and Unicode/ASCII block diagrams.**

## Why `human-diagram-mcp`?

- **No broken Mermaid syntax:** Automatically sanitizes node IDs and quotes special characters (`()`, `[]`) so diagrams render cleanly on GitHub, Notion, and Claude.
- **Dual Output:** Generates both **Mermaid** (`flowchart`, `sequenceDiagram`) and **crisp Unicode box-and-arrow ASCII diagrams** for terminals, PRs, and READMEs.
- **Zero External Dependencies:** Pure Python 3.10+ standard library over stdio JSON-RPC 2.0.

## Installation

```bash
pip install -e .
```

## Claude Desktop / Cursor / MCP Configuration

```json
{
  "mcpServers": {
    "human-diagram": {
      "command": "python",
      "args": ["-m", "human_diagram_mcp"]
    }
  }
}
```

## Available MCP Tools

- `generate_block_diagram` — Generates grouped Mermaid flowcharts and Unicode ASCII box diagrams.
- `generate_sequence_diagram` — Generates clean Mermaid sequence diagrams with safe participant aliases.

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT
