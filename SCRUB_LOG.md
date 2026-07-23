# Scrub log — hermes-agent-skills

**Date:** 2026-07-23
**Source:** `~/.hermes/skills/` (agent-created subset) → scratch `~/scratch/hermes-skills-scrub/` → public repo `light-saber/hermes-agent-skills`
**Repo commit:** (filled at end of run)
**Parent agent:** Momo (Hermes Agent)
**User / packager:** light-saber / GitHub `light-saber`

## Privacy grep anchors used

Standard anchors from `publish-agent-skills-to-github/references/per-user-context-anchors.md`, extended with the user's specific context:

- Personal names: `Sachin`, `Vipanchika`, `Aprameya`
- Property / builder: `Brigade`, `HDFC home loan`
- Insurer / hospital / brokerage: `Niva Bupa`, `Manipal`, `Fidelity NetBenefits`
- IDs: `bcapa5584n` (PAN), `MH015458785` (UHID), `9480372942` (phone), `iiit.sachin@gmail.com` (email)
- Discord IDs: `1517129309100183615`, `1526399783626080458`, `1467888591735623793`
- Network: `tail845496.ts.net`, `sachins-mac-mini`

## Files excluded (whole skill)

| Skill | Reason |
|---|---|
| `delegate-vs-cron-routing` | Personal routing decisions tied to user's specific sub-agent roster |
| `indian-bank-expense-digest` | Personal bank parsing workflow |
| `personalized-assistance-profile` | By definition personal, not generalizable |

## Files scrubbed (REPLACE substitutions)

| File | Line | Original | Replacement |
|---|---|---|---|
| `financial-analysis/stockman/SKILL.md` | 5 | `author: Sachin` | `author: <user>` |
| `financial-analysis/stockman/SKILL.md` | 125 | "HDFC home loan" | "<home loan>" |
| `financial-analysis/stockman/references/backtest-june-2026.md` | 35 | "Sachin's holdings" | "<user>'s holdings" |
| `financial-analysis/stockman/references/portfolio-iq7128.md` | 49 | "HDFC MID CAP FUND" | "<mid-cap fund>" |
| `autonomous-ai-agents/hermes-gateway-ops/SKILL.md` | 162 | "Sachin's explicit rule" | "<user>'s explicit rule" |
| `autonomous-ai-agents/hermes-gateway-ops/SKILL.md` | 223 | "Sachin's preference" | "<user>'s preference" |
| `autonomous-ai-agents/hermes-gateway-ops/SKILL.md` | 250 | "Sachin has $50 in Linkup credits" | "<user> has $50 in Linkup credits (example)" |
| `autonomous-ai-agents/hermes-gateway-ops/references/linkup-setup.md` | 25 | "Sachin has $50 credits" | "<user> has $50 credits (example)" |
| `autonomous-ai-agents/hermes-gateway-ops/references/linkup-setup.md` | 52 | "Sachin has $50 in credits (Jul 2026)" | "<user> has $50 in credits (example)" |
| `absorbed/himalaya-thread-search/SKILL.md` | 38 | `subject "Brigade"` | `subject "<builder>"` |
| `absorbed/himalaya-thread-search/SKILL.md` | 200 | `Sachin Acharya <iiit.sachin@gmail.com>` | `<user> <user-email>` |
| `absorbed/himalaya-thread-search/SKILL.md` | 208 | `Sachin` | `<user>` |
| `productivity/discord-channel-document-archive/references/email-source-archive.md` | 93 | "Sachin asked" | "<user> asked" |
| `productivity/markitdown/SKILL.md` | 5 | `author: Sachin` | `author: <user>` |

## Files intentionally NOT scrubbed (teach the scrub pattern)

| File | Reason |
|---|---|
| `software-development/publish-agent-skills-to-github/references/per-user-context-anchors.md` | Reference document — *teaches* the privacy anchors using worked examples. Each example is labeled as an example. |
| `software-development/publish-agent-skills-to-github/references/scrub-log-template.md` | Template for documenting scrubs — contains illustrative examples. |

## Bundled skills excluded (not agent-created)

All 102 skills with `created_by=null` in `.usage.json` were excluded — they are upstream bundled skills, not authored by the agent. Examples: `gif-search`, `obsidian`, `notion`, `apple-notes`, `hermes-agent`, `himalaya`, `apple-reminders`, etc.

## Verification

Final grep on the published repo HEAD must return zero hits for personal-context anchors (excluding the two intentional reference files above).