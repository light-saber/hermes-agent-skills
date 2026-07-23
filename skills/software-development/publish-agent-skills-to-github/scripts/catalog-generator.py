#!/usr/bin/env python3
"""
catalog-generator.py — Walk skills/<category>/<skill>/SKILL.md,
emit a markdown catalog table (category, skill, description).

Usage:
    python3 scripts/catalog-generator.py skills/ >> SKILL_CATALOG.md

Reads YAML frontmatter (between --- markers) at the top of each SKILL.md.
"""

import re
import sys
from pathlib import Path


def extract_frontmatter(text: str) -> dict:
    """Pull `key: value` lines out of YAML frontmatter."""
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    fm = text[3:end]
    out = {}
    for line in fm.splitlines():
        line = line.rstrip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, _, value = line.partition(":")
        value = value.strip().strip('"').strip("'")
        # Skip keys whose value spans multiple lines (rare in skill frontmatter)
        if value and not value.startswith("["):
            out[key.strip()] = value
    return out


def main(roots: list[str]) -> int:
    if not roots:
        roots = ["skills/"]

    rows = []
    for root in roots:
        root_path = Path(root)
        if not root_path.exists():
            print(f"warn: {root} does not exist", file=sys.stderr)
            continue
        for skill_md in sorted(root_path.rglob("SKILL.md")):
            rel = skill_md.relative_to(root_path)
            parts = rel.parts[:-1]  # drop 'SKILL.md'
            category = parts[0] if parts else "(root)"
            skill = "/".join(parts[1:]) if len(parts) > 1 else parts[0]
            text = skill_md.read_text(errors="replace")
            fm = extract_frontmatter(text)
            name = fm.get("name", skill)
            desc = fm.get("description", "").strip().strip('"').strip("'")
            # Truncate long descriptions
            if len(desc) > 90:
                desc = desc[:87] + "..."
            rows.append((category, name, desc))

    if not rows:
        print("error: no SKILL.md files found", file=sys.stderr)
        return 1

    # Emit markdown table
    print("| Category | Skill | Description |")
    print("|---|---|---|")
    for category, name, desc in rows:
        # Escape pipes in description
        desc_escaped = desc.replace("|", "\\|")
        print(f"| {category} | `{name}` | {desc_escaped} |")
    print()
    print(f"_Total: {len(rows)} skills across {len({r[0] for r in rows})} categories._")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
