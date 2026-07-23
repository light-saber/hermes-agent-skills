# Email-Sourced Document Archive

This reference covers the sibling variant of the main skill: the user says
"check my email," "my CA sent some docs," or "save the attachments from that
thread." The destination shape and indexing are identical to the Discord path;
only the **discovery**, **download**, and **thread-reconstruction** steps
differ. Use the hermes-bundled `himalaya` skill (or `~/.local/bin/himalaya`)
plus the patterns below.

## When to prefer this path

- Source is IMAP (Gmail, etc.) reachable via himalaya, not Discord.
- The user names a person (CA, broker, vendor) rather than a channel.
- Attachments are non-public and tied to a profile/engagement (e.g.
  CA Hollamitran & Co. LLP for AY2026-27 ITR filing).

For the Discord variant, skip this reference entirely and follow the main
SKILL.md workflow.

## Step 1 — Discover the relevant thread

```bash
himalaya envelope list --output json --page-size 500 > /tmp/inbox.json
```

Then filter with Python for the relevant sender / subject — do **not** rely
on himalaya's search query DSL:

```python
import json
data = json.load(open('/tmp/inbox.json'))
# adjust filters per the user's hint (sender domain, subject keyword, etc.)
hits = [m for m in data
        if 'hollamitran' in (m['from']['addr'] or '').lower()
        or 'tax' in (m['subject'] or '').lower()]
for m in hits:
    print(m['id'], m['date'], m['from']['addr'], m['subject'],
          'ATTACH' if m.get('has_attachment') else '')
```

> Pitfall: `himalaya envelope list from:foo` is rejected with
> `found ':' expected space after 'from'`. Always pipe JSON and filter in
> Python.

## Step 2 — Reconstruct the conversation, don't just grab attachments

A CA / vendor thread often contains the most useful context (outstanding
inputs the user must provide, Open questions like a Section 54F refund claim,
passwords the user shared in the body of the message). Read each message
end-to-end before downloading:

```bash
himalaya message read --output plain <MSG_ID>
```

Walk the thread by reading the latest reply first, then following the
`On <date>, <person> wrote:` quoted text. Capture, in the inventory:

- sender + role (CA, coordinator, broker, vendor)
- `Date:` headers in chronological order
- quotes of the user's own earlier messages that contain passwords, account
  numbers, or open commitments
- any unanswered question from the user

## Step 3 — Extract and dedupe attachments

Walk each message ID in the thread:

```bash
himalaya attachment download -d /root/.hermes/profiles/<profile>/workspace/<domain>/<period>/ <MSG_ID>
```

> Pitfall: the flag is `-d / --downloads-dir`, **not** `--dir`. Confirm with
> `himalaya attachment download --help` if a flag is rejected.

Dedupe by `filename` across the thread — vendors commonly re-attach the
same checklist template on every reply. Prefer the **most recent** by
`Date:` header for the same filename; log the dropped earlier copy in the
inventory README so it can be recovered if needed.

## Step 4 — Inventory + sensitivity

The inventory `README.md` for an email-sourced archive differs from a
Discord-sourced one in three ways:

1. **Add a "Thread timeline"** table — `Date`, `From`, `Note`. This is the
   single most useful artifact when the user comes back later and says "what
   did my CA ask for?"
2. **Add a "Outstanding inputs" section** — bullet list every concrete
   request the CA/vendor made of the user (loan balances, holding statements,
   completed Excel templates). Users forget these.
3. **Add an "Open item to flag"** for any **unanswered** user question that
   exists in the thread, surfaced to the reply chat (e.g. "<user> asked
   about a Section 54F refund on 15 Jul — no reply yet").

## Step 5 — Sensitive data from email bodies

Email bodies almost always contain more sensitive strings than Discord
messages: PANs, Form 16 passwords, Aadhaar fragments, IFSC codes, account
numbers, addresses. Same rule as the main skill Pitfall 4 — **never** echo
those strings into the reply chat or into any public-facing artifact. The
inventory may stay rich because the README lives in a private workspace,
but never paste a password into a Discord message.

## Step 6 — Index identically

`viking_add_resource` with the same `parent='viking://user/sachin/resources/<domain>/'`
as the corresponding Discord archives, so future searches surface both
sources. Name the directory consistently with the channel-archive
convention — `CA_<VendorName>/` or `<topic>-<vendor>/`.

## Verification

- `himalaya envelope list --output json` and `grep -i <vendor domain>` shows
  every message acknowledged.
- `ls -la <archive-dir>` includes every attachment that you saw flagged
  `ATTACH` in discovery, plus `image.png` / signature images, plus
  `README.md`.
- `cat <archive-dir>/README.md` includes the **Thread timeline**,
  **Outstanding inputs**, and **Open item to flag** sections — not just a
  bare file list.
- `viking_search` for a distinctive filename fragment returns the indexed
  URI under `viking://user/sachin/resources/<domain>/<archive>/`.
