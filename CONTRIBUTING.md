# Contributing

Thanks for sharing a skill. A few conventions to keep this repo coherent:

## Skill format

Every skill lives at `skills/<category>/<skill-name>/SKILL.md`. Required frontmatter:

```yaml
---
name: skill-name           # kebab-case, matches the directory
description: "..."          # one-line, ≤ 200 chars, what triggers it
version: 1.0.0
author: Your Name
license: MIT
platforms: [linux, macos]  # or windows where applicable
metadata:
  hermes:
    tags: [tag1, tag2]
    related_skills: [other-skill]
---
```

Body in Markdown. Use H2 sections so the agent can pick the right section on demand.

## What to include

- **Patterns that worked for you**, not generic tutorials
- **Concrete commands and pitfalls** — the kind of thing you had to discover the hard way
- **References**, **templates**, and **scripts** in subdirectories when they help

## What not to include

- **Personal context** — your name, account IDs, bank/builder names, MAC hostnames, Discord channel IDs. Run the `publish-agent-skills-to-github` skill's scrub pass before committing.
- **Secrets** — API keys, tokens, anything that shouldn't be public.
- **Vendor-specific opinions as features** — "this works because of our team's setup" usually means it doesn't generalize.

## Commit hygiene

One skill per commit when practical. Reference issue numbers in commit messages. Use the `pre-public-commit-audit` skill before merging any PR that touches prose.

## License

MIT, same as the parent repo.