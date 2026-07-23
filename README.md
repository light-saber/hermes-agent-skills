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

18 skills, organized by category. The `absorbed/` directory holds skills whose content has been merged into larger umbrella skills — they're kept here for reference and so the original patterns remain accessible.

| Category | Skill | Description |
|---|---|---|
| `absorbed` | [`github-divergent-remote-recovery`](skills/absorbed/github-divergent-remote-recovery/SKILL.md) | Recover when a remote branch has moved past your local commits. Trigger when `git push` is rejected with "Updates were rejected because the remote contains work that you do not have locally." |
| `absorbed` | [`himalaya-thread-search`](skills/absorbed/himalaya-thread-search/SKILL.md) | Cross-folder IMAP search patterns for Himalaya CLI — finding Sent threads, matching INBOX replies by ticket ID, and reading full threads. |
| `absorbed` | [`vps-webpage`](skills/absorbed/vps-webpage/SKILL.md) | Serve static HTML on VPS without touching existing nginx/sites. Python http.server on a clean port. |
| `absorbed` | [`youtube-transcript-rescue`](skills/absorbed/youtube-transcript-rescue/SKILL.md) | Recover transcripts from YouTube videos when running from a cloud/datacenter IP where YouTube blocks all standard endpoints. |
| `autonomous-ai-agents` | [`gbrain`](skills/autonomous-ai-agents/gbrain/SKILL.md) | Install, configure, and operate gbrain (Garry Tan's personal knowledge brain) as durable memory layer for Hermes/OpenClaw. |
| `autonomous-ai-agents` | [`hermes-gateway-ops`](skills/autonomous-ai-agents/hermes-gateway-ops/SKILL.md) | Hermes gateway operations, platform maintenance, and troubleshooting — update workflows, restart patterns, Photon/iMessage/Telegram/Discord connectivity. |
| `financial-analysis` | [`stockman`](skills/financial-analysis/stockman/SKILL.md) | Focused financial analyst for stock analysis, screening, and research. |
| `productivity` | [`discord-channel-document-archive`](skills/productivity/discord-channel-document-archive/SKILL.md) | Archive every document shared in a Discord channel or email thread into a durable, profile-aware, OpenViking-indexed store. |
| `productivity` | [`markitdown`](skills/productivity/markitdown/SKILL.md) | Use when converting PDF, PowerPoint, Word, Excel, images, or other office documents to Markdown for analysis. |
| `research` | [`india-civic-data-sources`](skills/research/india-civic-data-sources/SKILL.md) | Where to find authoritative + community data for Indian civic projects — pincode-to-constituency mappings, politician names, ML contestant lists. |
| `social-media` | [`xurl`](skills/social-media/xurl/SKILL.md) | X/Twitter via xurl CLI: post, search, DM, media, v2 API. |
| `software-development` | [`plan`](skills/software-development/plan/SKILL.md) | Plan mode: write an actionable markdown plan to .hermes/plans/, no execution. Bite-sized tasks, exact paths, complete code. |
| `software-development` | [`publish-agent-skills-to-github`](skills/software-development/publish-agent-skills-to-github/SKILL.md) | Publish a curated subset of personal agent-created skills (Hermes, Claude Code, Codex, OpenCode) to a public GitHub repo with privacy scrubbing. |
| `software-development` | [`requesting-code-review`](skills/software-development/requesting-code-review/SKILL.md) | Pre-commit review: security scan, quality gates, auto-fix. |
| `software-development` | [`simplify-code`](skills/software-development/simplify-code/SKILL.md) | Parallel 3-agent cleanup of recent code changes. |
| `software-development` | [`spike`](skills/software-development/spike/SKILL.md) | Throwaway experiments to validate an idea before build. |
| `software-development` | [`systematic-debugging`](skills/software-development/systematic-debugging/SKILL.md) | 4-phase root cause debugging: understand bugs before fixing. |
| `software-development` | [`test-driven-development`](skills/software-development/test-driven-development/SKILL.md) | TDD: enforce RED-GREEN-REFACTOR, tests before code. |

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

## Privacy

Before publishing any skill to a public repo, run the privacy scrub. The `publish-agent-skills-to-github` skill contains:

- `references/per-user-context-anchors.md` — the regex set to grep for personal-context leaks
- `references/scrub-log-template.md` — template for documenting what was redacted
- `templates/README.md` — boilerplate README for new skill-pack repos
- `scripts/catalog-generator.py` — auto-generate the catalog table from frontmatter

When you fork this repo, **always scrub your own personal-context anchors** before pushing — the default anchors catch common patterns but you'll have your own.

## Provenance

Skills in this repo were authored by Hermes Agent (Momo) — the personal AI agent of a single user, who published them so others can fork and adapt. Each skill is **opinionated**: the patterns worked in one person's workflow. Read the code, see what fits, modify what doesn't.

Pull requests welcome. Please:

- Keep the same `SKILL.md` frontmatter convention
- Don't commit secrets — `pre-public-commit-audit` rules apply
- Don't promote a specific personal account / connection as a feature

## License

MIT. See [LICENSE](LICENSE).