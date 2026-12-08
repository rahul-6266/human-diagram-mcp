"""Humanized Mermaid and Unicode/ASCII block diagram generators."""

from __future__ import annotations

import re
from typing import Iterable


def _safe_id(raw: str) -> str:
    """Convert any human label into a valid Mermaid node identifier."""
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", raw.strip())
    if not cleaned or cleaned[0].isdigit():
        cleaned = f"n_{cleaned}"
    return cleaned


def _quote_label(label: str) -> str:
    """Quote Mermaid labels safely so parentheses/brackets never break rendering."""
    escaped = label.replace('"', "'").strip()
    return f'"{escaped}"'


def generate_block_diagram(
    title: str,
    blocks: list[dict[str, str]],
    connections: list[dict[str, str]],
    direction: str = "LR",
    style: str = "both",
) -> dict[str, str]:
    """Generate humanized Mermaid and/or Unicode box block diagrams."""
    dir_norm = direction.upper() if direction.upper() in ("LR", "TD", "TB", "RL") else "LR"
    result: dict[str, str] = {"title": title}

    if style in ("mermaid", "both"):
        lines: list[str] = [f"%% {title}", f"flowchart {dir_norm}"]
        groups: dict[str, list[dict[str, str]]] = {}
        ungrouped: list[dict[str, str]] = []

        for b in blocks:
            grp = (b.get("group") or "").strip()
            if grp:
                groups.setdefault(grp, []).append(b)
            else:
                ungrouped.append(b)

        for b in ungrouped:
            nid = _safe_id(b["id"])
            lbl = _quote_label(b.get("label") or b["id"])
            lines.append(f"    {nid}[{lbl}]")

        for grp_name, grp_blocks in groups.items():
            gid = _safe_id(grp_name)
            lines.append(f"    subgraph {gid}[{_quote_label(grp_name)}]")
            for b in grp_blocks:
                nid = _safe_id(b["id"])
                lbl = _quote_label(b.get("label") or b["id"])
                lines.append(f"        {nid}[{lbl}]")
            lines.append("    end")

        for c in connections:
            src = _safe_id(c["from"])
            dst = _safe_id(c["to"])
            edge_lbl = (c.get("label") or "").strip()
            if edge_lbl:
                lines.append(f'    {src} -->|"{edge_lbl.replace(chr(34), chr(39))}"| {dst}')
            else:
                lines.append(f"    {src} --> {dst}")

        result["mermaid"] = "\n".join(lines)

    if style in ("ascii", "both"):
        result["ascii"] = render_ascii_flow(title, blocks, connections)

    return result


def render_ascii_flow(
    title: str,
    blocks: Iterable[dict[str, str]],
    connections: Iterable[dict[str, str]],
) -> str:
    """Render a clean, human-readable Unicode box-and-arrow diagram."""
    block_list = list(blocks)
    conn_list = list(connections)
    label_map = {b["id"]: (b.get("label") or b["id"]).strip() for b in block_list}
    lines: list[str] = [f"=== {title} ===", ""]

    if not conn_list:
        for b in block_list:
            lbl = label_map[b["id"]]
            bar = "─" * (len(lbl) + 2)
            lines.extend([f"┌{bar}┐", f"│ {lbl} │", f"└{bar}┘"])
        return "\n".join(lines)

    for idx, c in enumerate(conn_list):
        src_lbl = label_map.get(c["from"], c["from"])
        dst_lbl = label_map.get(c["to"], c["to"])
        edge_lbl = (c.get("label") or "").strip()
        arrow = f"──[{edge_lbl}]──▶" if edge_lbl else "────▶"

        src_bar = "─" * (len(src_lbl) + 2)
        dst_bar = "─" * (len(dst_lbl) + 2)
        pad_arrow = " " * len(arrow)

        lines.append(f"┌{src_bar}┐  {pad_arrow}  ┌{dst_bar}┐")
        lines.append(f"│ {src_lbl} │  {arrow}  │ {dst_lbl} │")
        lines.append(f"└{src_bar}┘  {pad_arrow}  └{dst_bar}┘")
        if idx < len(conn_list) - 1:
            lines.append("")

    return "\n".join(lines)


def generate_sequence_diagram(
    title: str,
    participants: list[str],
    steps: list[dict[str, str]],
) -> str:
    """Generate a clean Mermaid sequenceDiagram with safe participant aliases."""
    lines: list[str] = [f"%% {title}", "sequenceDiagram"]
    for p in participants:
        pid = _safe_id(p)
        lines.append(f"    participant {pid} as {p.strip()}")
    for s in steps:
        src = _safe_id(s["from"])
        dst = _safe_id(s["to"])
        msg = (s.get("message") or "").strip()
        arrow = "-->>" if s.get("async") == "true" else "->>"
        lines.append(f"    {src}{arrow}{dst}: {msg}")
    return "\n".join(lines)
