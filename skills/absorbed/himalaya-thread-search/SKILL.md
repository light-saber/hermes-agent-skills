---
name: himalaya-thread-search
description: Cross-folder IMAP search patterns for Himalaya CLI — finding Sent threads, matching INBOX replies by ticket ID, and reading messages reliably. Use when a task needs reconstructing an email conversation across folders (e.g. "find my old escalation thread", "what did I send X about Y"). Covers the `--output` arg-position parser pitfall, Gmail UID namespace split between Sent/All Mail/INBOX, the silent-empty-`message read` modes (no `--folder`, wrong folder, wrong namespace), the WARN-log-stdout contamination trap, and the "read the newest reply to recover the quoted thread" recipe.
version: 1.0.0
author: hermes
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [Email, Himalaya, IMAP, Workflow]
---

# Finding Old Email Threads with Himalaya

Reusable workflow for any "find my old mail on issue X" task — escalations,
billing disputes, support tickets, vendor follow-ups, etc.

## When to Use

The user asks: "find my old thread on…", "what did I send X about Y",
"check my email for…", "look up that escalation mail", "pull up the
conversation about the parking issue", etc. Tasks that span **both Sent
and INBOX** and need to be reconstructed chronologically.

## Core Pattern

1. **Search both folders.** Outbound lives in `Sent`, replies in `INBOX`.
   Subject-only IMAP search often misses one side.
2. **Extract ticket/ID numbers from the escalation first.** Once you have
   IDs (e.g. `1160567`, `1188304`, `Issue ID: 105243`), search INBOX by
   subject containing them.
3. **Read oldest → newest** to reconstruct the full arc.

## Commands

```bash
# Subject search in default folder (INBOX):
himalaya envelope list subject "<builder>" --output json

# Sent folder explicitly:
himalaya envelope list --folder Sent --output json

# Filter by sender:
himalaya envelope list from here4you@brigadegroup.com --output json

# Always pipe list output to JSON file for python/jq parsing:
himalaya envelope list --folder Sent --output json > /tmp/sent.json
```

## PITFALL: `message read` returns SILENT EMPTY output — three ways it fails silently

This is the gotcha that bit me. `himalaya message read` can produce silent
empty stdout in **three** situations, all with exit code 0 and no error:

1. **No `--folder` flag.** Running `himalaya message read <ID>` after
   listing via `--folder Sent` reads from INBOX context and the ID doesn't
   match — empty output.
2. **`--folder` points to the wrong folder.** Even with the flag, if your
   ID came from `[Gmail]/All Mail` but you pass `--folder "[Gmail]/Sent Mail"`,
   you get the same empty output. **The error is silently swallowed.**
3. **Wrong layer of the namespace.** See the Gmail ID-namespace pitfall below.

**The diagnostic trick that always works:**

```bash
himalaya message read <ID> --folder <FOLDER> --output plain > /tmp/m.txt 2>/dev/null
[ -s /tmp/m.txt ] && cat /tmp/m.txt || echo "EMPTY — check folder flag and namespace"
```

`himalaya` folder context does **not** carry over between commands. Every
`message read` needs its own `--folder`. **And the folder has to be the one
whose `envelope list` produced this ID.**

**Correct syntax:**

```bash
# WRONG — silent empty output
himalaya message read 3149
himalaya message read 3149 --folder Sent     # if 3149 came from a different folder

# CORRECT
himalaya message read 3149 --folder Sent --output plain > /tmp/m.txt
```

## PITFALL: `message read` can hang on long quoted-reply chains

Some thread messages with deep reply chains (~80+ quoted lines) caused
`terminal()` to block past its timeout. Mitigations:

```bash
# Set explicit timeout when redirecting:
timeout 60 himalaya message read 3149 --folder Sent --output plain > /tmp/m.txt 2>/dev/null

# Or strip headers to reduce output:
himalaya message read 3149 --folder Sent --no-headers --output plain
```

## PITFALL: `envelope list subject "X"` sometimes returns nothing

Subject search is fragile on short queries or queries with special
characters. Fallbacks:

1. List the whole folder, filter with python — reliable for < 1000 messages.
2. Try `envelope list from <sender>` if you know the other party.
3. Search INBOX by extracted ticket IDs found in your outbound.

### PITFALL: `--output` arg position breaks subject search

The himalaya CLI's argument parser sometimes consumes `--output` (and
`--format`) as a continuation of the search-filter words *if* the flags
appear AFTER the search terms. The failure modes:

```bash
# FAILS — parser treats "Nande Heights" as the search query and "--output json"
# as more filters. Errors with "found 'H'/'N' expected space, 'and', 'or', or end of input"
himalaya envelope list subject "Nande Heights" --output json
himalaya envelope list --folder "[Gmail]/All Mail" subject "Nande Heights" --output json
himalaya envelope list subject "Nande" --output json

# WORKS — flag comes BEFORE the search terms
himalaya envelope list --output json subject "Nande Heights"
himalaya envelope list --output json --folder "[Gmail]/All Mail" subject "Nande"
```

Rule: **put `--output json` (or any global flag) right after `envelope list`,
before any folder flag and search terms.** Same pattern for other commands
that mix flags and search filters.

### PITFALL: Gmail uses independent UID namespaces per virtual folder

On Gmail, `INBOX`, `[Gmail]/Sent Mail`, `[Gmail]/All Mail`, and any other
virtual folder each have their **own** IMAP UID namespace. The same email
may be ID `3249` in `[Gmail]/Sent Mail` and ID `143300` in `[Gmail]/All Mail`
(observed in a 2026-07 real session — same outbound reply had two
completely different IDs). This means:

- **Always pass `--folder` to every `message read`** (already covered above).
- **The folder you pass must be the SAME folder whose `envelope list` produced the ID.** Listing in `[Gmail]/All Mail` and reading with `--folder "[Gmail]/Sent Mail"` will silently return empty.
- **For thread reconstruction, prefer `[Gmail]/All Mail`** when it's available — it contains both inbound and outbound messages under one namespace, so you don't have to cross-correlate two ID spaces. Find it via `himalaya folder list` first.

### PITFALL: don't trust `envelope list` to find your own outbound

Gmail IMAP often has a propagation delay before a message you sent appears
in `INBOX` replies-collection. If you sent a reply and want to review it
from the same CLI session that just sent the recipient's reply:

1. Check `[Gmail]/Sent Mail` — your outbound usually lands here within seconds.
2. Check `[Gmail]/All Mail` — same content, different ID namespace, often faster indexing.
3. As a last resort, look in INBOX with `from:your-own-address` filter.

## Recommended Order of Operations

```bash
# 1. List Sent, filter by keyword via python
#    (--output BEFORE folder + search terms, see pitfall above)
himalaya envelope list --output json --folder Sent > /tmp/sent.json

# 2. Read each candidate with --folder Sent, verify non-empty
himalaya message read <ID> --folder Sent --output plain > /tmp/m.txt 2>/dev/null
[ -s /tmp/m.txt ] && cat /tmp/m.txt || echo "EMPTY"

# 3. Cross-check INBOX for replies (search by ticket ID)
himalaya envelope list --output json subject "<TICKET_ID>" > /tmp/inbox_hits.json

# 4. Read inbound replies
himalaya message read <ID> --output plain > /tmp/in.txt
[ -s /tmp/in.txt ] && cat /tmp/in.txt || echo "EMPTY"

# 5. Build timeline: oldest outbound → newest, then inbound replies inline.
```

### RECIPE: read newest INBOX message to get the full quoted thread

For long threads where the latest inbound message exists, **read just the
latest inbound first** — its body contains the entire reply chain quoted
inline (forwards, reply-alls, etc.). You get the full context in one
command instead of N round-trips. Then only fetch earlier messages if you
need attachments or sender timestamps.

## Companion Skill

Pairs naturally with the bundled `himalaya` skill (which covers
configuration, compose/send, folder aliases). This one covers the **read &
reconstruct** workflow specifically, plus the **draft-and-defer-send** workflow below.

## Drafting Emails for Later Review — Save to Gmail Drafts

When the user asks you to "draft" or "keep ready" an email rather than send
it immediately, the standard workflow is: (a) save a local `.txt` file in MML
form, (b) save it to Gmail Drafts via `template save`, optionally (c) set a
cron reminder for a later review-and-send handoff. The user explicitly
prefers this loop because they review in Gmail before sending — "I'll review
in Gmail once and then send it."

### Save a draft to Gmail Drafts

```bash
# 1. Draft locally first (From/To/Cc/Subject + blank line + body)
cat > /tmp/draft.txt << 'EOF'
From: <user> <<user-email>>
To: recipient@example.com
Cc: cc@example.com
Subject: Re: something — Reference: TICKET 123

Body text here.

Thanks,
<user>
EOF

# 2. Save to Gmail Drafts (NOT send)
cat /tmp/draft.txt | himalaya --quiet template save --folder "[Gmail]/Drafts"
```

**Key points:**
- `--quiet` suppresses the `WARN imap_codec::response: Rectified missing text to "..."` warning that leaks into stdout and breaks downstream pipes / JSON parsing.
- `template save` requires `--folder` (or a `folder.aliases.drafts` config entry pointing at `[Gmail]/Drafts`). It compiles the MML into a proper MIME message and appends to the folder with the `\Draft` IMAP flag.
- Success output: `Template <ID> successfully saved to [Gmail]/Drafts`. **Capture and return the ID** so the user can locate it later.
- This is **not** the same as `template send` — nothing leaves the user's mailbox to any recipient.

### Verify the draft landed

```bash
himalaya message read <SAVED_ID> --folder "[Gmail]/Drafts" --output plain
```

Gmail's Drafts folder names vary (`Drafts`, `[Gmail]/Drafts`, `[Google Mail]/Drafts`) — `himalaya folder list` once to learn the exact name on a new account, then use it verbatim.

### Defer-send with a cron reminder

Common shape: "draft this, I want to send tomorrow at 10 AM" or "draft and
remind me tomorrow morning, I'll review and send." Pair the save-to-Drafts
above with a one-shot cron job:

```bash
# Schedule for "tomorrow 10 AM IST" — 04:30:00Z for 10:00 Asia/Kolkata
cronjob action=create \
  schedule="2026-07-10T04:30:00" \
  name="Send <recipient> follow-up" \
  prompt="<self-contained prompt: show draft, ask user to confirm, send via himalaya only after explicit go-ahead>" \
  skills=["himalaya"]
```

**The cron prompt must NOT auto-send.** It should re-display the draft body
and wait for the user to reply "send it" in the session. Auto-sending
without explicit confirmation has bitten this profile before — escalate-by-default
is not what reviewers want.

Always tell the user the cron job ID returned (e.g. `efba2e34a4d3`) so they
can list and cancel it later.

### PITFALL: the WARN log line contaminates pipes

`himalaya` emits `WARN imap_codec::response: Rectified missing text to "..."` to stderr for some IMAP responses, especially on Gmail folders. Pipelines like `... | python3 -c "json.load(sys.stdin)"` will fail because the WARN line precedes the JSON.

**Workarounds — use the first that fits:**

```bash
# Preferred — silent the warning
cat draft.txt | himalaya --quiet template save --folder "[Gmail]/Drafts"

# Or — redirect stderr away, but you'll still see it if shell merges streams
cat draft.txt | himalaya template save --folder "[Gmail]/Drafts" 2>/dev/null

# Or — write to file first, parse the file
himalaya message read <ID> --folder ... --output plain > /tmp/m.txt 2>&1
python3 -c "import json; json.load(open('/tmp/m.txt'))"
```

`--quiet` is the cleanest fix; use it whenever piping himalaya output into another command.

### PITFALL: placeholder fields in drafts

When drafting for later review, placeholders in the body (e.g. `[mobile number]`, `[date]`) are fine — the user expects to edit before sending. But also place **explicit placeholders in headers** if anything might change (Reply-To, In-Reply-To, attachment references). Flag those to the user in your summary: "I left [mobile number] as a placeholder — paste your number, or tell me to fill it before send."
