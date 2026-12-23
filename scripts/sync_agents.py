#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sync_agents.py - Génère les fichiers agents pour OpenCode et Claude Code
à partir d'une source unique dans /agents-src/<nom>.md.

Pour chaque fichier agents-src/<nom>.md :
- .opencode/agents/<nom>.md : frontmatter OpenCode (description, mode: subagent,
  permissions) + corps = prompt système.
- .claude/agents/<nom>.md : frontmatter Claude Code (name, description, tools) + corps.

Le corps (prompt système) est identique pour les deux outils.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENTS_SRC = ROOT / "agents-src"
OPENCODE_AGENTS = ROOT / ".opencode" / "agents"
CLAUDE_AGENTS = ROOT / ".claude" / "agents"

AGENT_NAMES = [
    "redacteur-cours",
    "verificateur-technique",
    "graphiste-schemas",
    "mise-en-page-a4",
    "evaluateur",
    "dev-simulateur",
]


def parse_agent(md_text: str) -> dict:
    """Extrait description et system depuis un fichier agents-src."""
    # Description : première ligne commençant par # ou une ligne 'description:'
    desc_match = re.search(r"^#\s*Agent\s*:\s*(.+)$", md_text, re.MULTILINE)
    title = desc_match.group(1).strip() if desc_match else "agent"
    description = f"Agent {title} du projet cours-bacpro-mee."

    # Le corps commence après le titre
    body_start = md_text.find("\n", md_text.find("# Agent :"))
    system = md_text[body_start:].strip() if body_start != -1 else md_text.strip()

    return {"name": title.lower().replace(" ", "-"), "description": description, "system": system}


def frontmatter_opencode(agent: dict) -> str:
    lines = ["---", f"description: {agent['description']}", "mode: subagent", "permissions:", "  - action: read", '    resource: "*"', "    effect: allow", "  - action: edit", '    resource: "*"', "    effect: allow", "  - action: shell", '    resource: "*"', "    effect: ask", "---", "", agent["system"], ""]
    return "\n".join(lines)


def frontmatter_claude(agent: dict) -> str:
    lines = ["---", f"name: {agent['name']}", f"description: {agent['description']}", "tools:", "  - Read", "  - Write", "  - Edit", "  - Bash(git *)", "---", "", agent["system"], ""]
    return "\n".join(lines)


def main() -> int:
    OPENCODE_AGENTS.mkdir(parents=True, exist_ok=True)
    CLAUDE_AGENTS.mkdir(parents=True, exist_ok=True)

    generated = 0
    for name in AGENT_NAMES:
        src = AGENTS_SRC / f"{name}.md"
        if not src.exists():
            print(f"[skip] {src} introuvable", flush=True)
            continue
        agent = parse_agent(src.read_text(encoding="utf-8"))

        oc_path = OPENCODE_AGENTS / f"{name}.md"
        oc_path.write_text(frontmatter_opencode(agent), encoding="utf-8")

        cc_path = CLAUDE_AGENTS / f"{name}.md"
        cc_path.write_text(frontmatter_claude(agent), encoding="utf-8")

        print(f"[ok] {name} -> .opencode/agents/{name}.md + .claude/agents/{name}.md", flush=True)
        generated += 1

    print(f"{generated} agent(s) généré(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
