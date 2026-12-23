#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sync_commands.py - Génère les fichiers commandes pour OpenCode et Claude Code
à partir d'une source unique dans /commands-src/<nom>.md.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMANDS_SRC = ROOT / "commands-src"
OPENCODE_COMMANDS = ROOT / ".opencode" / "commands"
CLAUDE_COMMANDS = ROOT / ".claude" / "commands"

COMMAND_NAMES = [
    "nouvelle-sequence",
    "build-pdf",
    "verifier",
    "pronote",
    "nouveau-simulateur",
]


def main() -> int:
    OPENCODE_COMMANDS.mkdir(parents=True, exist_ok=True)
    CLAUDE_COMMANDS.mkdir(parents=True, exist_ok=True)

    generated = 0
    for name in COMMAND_NAMES:
        src = COMMANDS_SRC / f"{name}.md"
        if not src.exists():
            print(f"[skip] {src} introuvable", flush=True)
            continue
        body = src.read_text(encoding="utf-8")

        # OpenCode : frontmatter YAML + template = corps
        oc = ["---", f"description: Commande /{name} du projet cours-bacpro-mee.", "---", "", body, ""]
        (OPENCODE_COMMANDS / f"{name}.md").write_text("\n".join(oc), encoding="utf-8")

        # Claude Code : même structure (slash command .md)
        cc = ["---", f"name: {name}", f"description: Commande /{name} du projet cours-bacpro-mee.", "---", "", body, ""]
        (CLAUDE_COMMANDS / f"{name}.md").write_text("\n".join(cc), encoding="utf-8")

        print(f"[ok] /{name} -> .opencode/commands/{name}.md + .claude/commands/{name}.md", flush=True)
        generated += 1

    print(f"{generated} commande(s) générée(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
