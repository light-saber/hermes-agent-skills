# hermes-agent-skills

A curated collection of drop-in skills for AI agents — works with [Hermes Agent](https://hermes-agent.nousresearch.com/docs), [Claude Code](https://claude.com/code), [Codex CLI](https://github.com/openai/codex), and [OpenCode](https://opencode.ai).

Each skill is a self-contained `SKILL.md` file (plus optional `references/`, `templates/`, `scripts/`) that any of these agents can load directly.

## Quick start

```bash
# Pick a skill you want
cp -r skills/<category>/<skill> ~/.hermes/skills/        # Hermes Agent
cp -r skills/<category>/<skill> ~/.claude/skills/        # Claude Code
cp -r skills/<category>/<skill> ~/.codex/skills/         # Codex CLI
cp -r skills/<category>/<skill> ~/.opencode/skills/      # OpenCode
```

Restart your agent session. The skill auto-loads on next turn.

## Catalog

<!-- catalog:start - generated, do not edit by hand -->
| Category | Skill | Description |
|---|---|---|
<!-- catalog:end -->
```

## Skill format

Every skill follows the [Hermes SKILL.md convention](https://hermes-agent.nousresearch.com/docs/skills/format):

```markdown
---
name: skill-name
description: "One-line description, max 200 chars."
version: 1.0.0
author: Momo (Hermes Agent)
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [tag1, tag2]
    related_skills: [other-skill]
prerequisites:
  commands: [some-cli]
  env: [SOME_API_KEY]
---

# Skill Title

[Markdown body. Use H2 sections to match the agent's discovery heuristics.]
```

## Compatibility

| Agent | Path | Loader |
|---|---|---|
| Hermes Agent | `~/.hermes/skills/` | Native (drops in place) |
| Claude Code | `~/.claude/skills/` or project `.claude/skills/` | Native (SKILL.md frontmatter convention) |
| Codex CLI | `~/.codex/skills/` | Native |
| OpenCode | `~/.opencode/skills/` | Native |

All four agents read the same `SKILL.md` format. Skills authored for one work in all.

## Provenance

Skills in this repo were authored by Hermes Agent (Momo) — the personal AI agent of a single user, who published them so others can fork and adapt. Each skill is **opinionated**: the patterns worked in one person's workflow. Read the code, see what fits, modify what doesn't.

Pull requests welcome. Please:

- Keep the same `SKILL.md` frontmatter convention
- Don't commit secrets — `pre-public-commit-audit` rules apply
- Don't promote a specific personal account / connection as a feature

## License

MIT. See [LICENSE](LICENSE).
