# Per-User Context Anchors — substitution table starter

This is a starter regex set for the privacy grep. **Extend with your own personal anchors** — the table below is a worked-example set for one user's context (Bangalore tech worker with an investment portfolio, an apartment under escalation, and a child in pediatric care). Replace items that don't apply to your context; add items that do.

## Always-on anchors (run every time)

```bash
# These catch the broadest personal-context shapes
git diff --name-only origin/main..HEAD | xargs grep -nE \
  "<PAN>|<Aadhaar>|<UHID>|<policy-number>|<account-id>|<phone>|<email>" \
  2>/dev/null
```

## Personal-context anchors (extend to your context)

| Category | Pattern | What it catches | Example leak |
|---|---|---|---|
| Personal names | `<FirstName>\|<FamilyName>\|<SpouseName>\|<ChildName>` | Real people | "Sachin" in a worked example |
| Property / builder | `<BuilderName>\|<ProjectName>\|<LocalityName>` | Real estate | "Brigade Nanda Heights" |
| Bank / lender | `<BankName>\|<LoanType>` | Financial institutions | "HDFC home loan" |
| Insurer | `<InsurerName>\|<PolicyName>` | Insurance | "Niva Bupa Health Recharge" |
| Hospital / doctor | `<HospitalName>\|<DoctorName>` | Healthcare | "Manipal Yeshwantpur" |
| Brokerage | `<BrokerageName>\|<PlanID>` | Investment accounts | "Fidelity NetBenefits" |
| Account IDs (numeric) | `\d{8,}` near a financial keyword | Long numeric IDs | UHID, account numbers |
| Indian PAN pattern | `[A-Z]{5}\d{4}[A-Z]` | PAN format | BCAPA5584N |
| Phone (India) | `\b[6-9]\d{9}\b` | 10-digit mobile | 9480372942 |
| Aadhaar (India) | `\b\d{4}\s?\d{4}\s?\d{4}\b` | 12-digit Aadhaar | — |
| Specific large amounts with context | `\d+\.\d+\s*Cr\|\d+\.\d+\s*Lakh\|Rs\.\s*\d{4,}` | Personal financial figures | "Rs.1.54Cr home loan" |
| Internal paths | `~/.hermes/\|/root/.hermes/\|profiles/[^/]+/workspace` | Agent internals | job paths, session IDs |
| Cron / session IDs | `job_id\|session_id\|channel_id` | Hermes IDs | "1526399783626080458" |
| Discord IDs | `\b1[0-9]{18,19}\b` | Snowflake IDs | "1526399783626080458" |
| Telegram IDs | `\b-?\d{10,12}\b` near chat context | Chat IDs | — |
| Tailscale hostname | `<tailnet-hostname>\|[a-z0-9-]+\.ts\.net` | Your tailnet | "tail845496.ts.net" |
| MAC hostname | your-mac-hostname | Local network name | "sachins-mac-mini" |
| Internal IPs | `192\.168\.\d+\.\d+\|10\.\d+\.\d+\.\d+` | LAN addresses | — |
| Provider model tier | `<YourModelID>\|<provider-tier-marker>` | Subscription tier | a model that pins you to a paying tier |

## What NOT to scrub

These are public tools and concepts; including them is fine:

- "Hermes Agent", "MiniMax-M3", "Kite", "OpenViking", "Claude Code", "Codex CLI", "OpenCode"
- Architectural patterns: "chief-of-staff", "sub-agent", "MCP tool"
- Counts and stats ("89 skills, 14 cron jobs")
- Generic workflow descriptions ("checks open property escalations")

## Save your anchor set

```bash
mkdir -p ~/scratch
# Copy the table above to ~/scratch/personal-anchors.txt, one regex per line
# Then every pre-publish run uses:
ANCHORS=$(cat ~/scratch/personal-anchors.txt | tr '\n' '|' | sed 's/|$//')
git diff --name-only origin/main..HEAD | xargs grep -nE "$ANCHORS" 2>/dev/null
```

As your context grows (new bank, new property, new family member), add to this file — don't memorize a checklist.
