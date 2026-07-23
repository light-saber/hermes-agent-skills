---
name: discord-channel-document-archive
description: Archive every document shared in a Discord channel or email thread into a durable, profile-aware, OpenViking-indexed store with checksums, dedup, and a human-readable inventory. Trigger when the user asks to "save the documents shared here," "review all the files in this channel and keep them," "archive everything I sent in #<channel>," "check my email and archive the docs my CA sent," or any variant of "I want my files somewhere I can come back to later." Covers both Messenger-style "save these for me" requests and explicit "review and summarize" requests. Also load when a profile workspace grows past a few files (tax, medical, project) and needs a discoverable home, and whenever an email thread with attachments needs to be folded into a profile workspace alongside channel-sourced documents.
version: 1.0.0
author: Momo
license: MIT
metadata:
  hermes:
    tags: [discord, archive, dedup, openviking, document-storage, profile-workspace]
    related_skills: [markitdown, ocr-and-documents, xlsx, pdf]
---

# Discord Channel Document Archive

## Overview

Channels like `#tax-assist`, `#medical`, and per-project rooms accumulate documents — PDFs from brokers, password-protected AIS/TIS PDFs, Excel PnLs, image receipts. Discord's CDN URLs expire, attachments don't show up in profile workspaces, and `~/.hermes/cache/` is treated as throwaway. This skill is the durable path: pull every attachment out of the channel, dedupe, store under a profile-aware directory, extract searchable Markdown, write an inventory, and index in OpenViking.

Use it whenever the user asks to archive what they shared in a channel, or whenever you're about to act on a set of channel attachments and realize they aren't durably stored yet.

## When to Use

Trigger phrases:
- "save the documents I shared here / in #<channel>"
- "archive these files somewhere permanent"
- "look back at the channel and keep everything that was shared"
- "I want to be able to come back to these later"
- Any time you discover essential attachments (tax docs, medical records, brokerage statements) are only in Discord CDN URLs that may expire.

Do NOT use for:
- A single one-off document the user shared and immediately asked about. Handle inline.
- Public channels where the documents are already mirrored elsewhere.

> **Where the email variant differs** — for `himalaya` flow, IMAP-fetched messages, decoding the conversation thread, and the gotchas of the himalaya CLI flags, see `references/email-source-archive.md`.

## Workflow

### 1. Discover the channel and message history

- Get the parent (non-thread) channel ID from the triggering message context.
- Call `discord(action='fetch_messages', channel_id=<parent>, limit=100)` with `before`/`after` snowflakes until you've seen the whole archive or hit the user's obvious "starting point" message ("here are my docs," "for tax assist," etc.).
- Inspect every `attachments[]` field. Record `filename`, `url`, `size`, `message_id`, `author_id`, and `timestamp`.

### 2. Deduplicate before downloading

Discord users re-upload the same file. Match on:
- Identical `filename` AND identical `size_bytes` → keep the **latest** by `timestamp` only if they differ; if everything matches (same name, same size, no edit history that suggests a change), keep the latest and silently drop the older.
- Identical `url` (some CDN URLs are URL-stable across re-uploads) → keep one.

Write the dedup decision into the inventory README later so the user can see what was dropped.

### 3. Pick the archive location

Use a profile-aware, fiscal-period-aware path:
```
/root/.hermes/profiles/<active-profile>/workspace/<domain>/<period>/
```
Examples that already exist or follow this convention:
- `~/.hermes/profiles/tax-assist/workspace/tax-docs/FY2025-26/`
- `~/.hermes/profiles/default/workspace/medical/Mar-Dec-2026/`
- `~/.hermes/cases/homebase/`

Pick `<domain>` from the channel purpose (`tax`, `medical`, `investments`, `<project-slug>`). If the user hasn't named the channel's purpose, ask once via `clarify`. Create the directory before downloading.

### 4. Download with verifiable integrity

Use the `terminal` tool (NOT `execute_code` — the cron-mode guard blocks it):
```bash
cd <archive-dir> && \
curl -fL --retry 3 --silent --show-error '<discord-cdn-url>' -o '<safe-filename>' && \
sha256sum '<safe-filename>' >> SHA256SUMS
```

Capture `bytes`, `sha256`, and original CDN URL into a manifest. Use the original `filename` from the Discord attachment (preserve Unicode, spaces, hyphens). If filename has characters that may confuse a shell, pass it via single-quotes with escaped single quotes — never rename and never lose original casing.

### 5. Extract searchable Markdown siblings

Create `<archive-dir>/markdown/` and mirror each archive file as a `.md`. Use `markitdown` if available; otherwise use direct libraries (always available here):

- **PDF (locked or unlocked):** `pypdfium2`
  ```python
  import pypdfium2 as pdf
  doc = pdf.PdfDocument(str(path), password='<pw>') if locked else pdf.PdfDocument(str(path))
  out = [f'# {path.name}\n']
  for i in range(len(doc)):
      out.append(f'\n## Page {i+1}\n\n' + doc[i].get_textpage().get_text_bounded())
  Path('markdown', path.stem + '.md').write_text('\n'.join(out), encoding='utf-8')
  ```
- **PDF (scanned, image-only):** load `ocr-and-documents` skill and follow its flow.
- **XLSX:** `openpyxl` with the iter_rows bounds fix — see Pitfall 1 below.
- **DOCX/PPTX:** `python-docx` / `python-pptx` directly, or `markitdown` if installed.

Skip extraction for files that are pure images with no OCR need (the user can ask separately). Always emit one Markdown per source file so the user can `grep` the archive.

### 6. Write the inventory README

In the archive directory root, write `README.md` with:
1. **Header** — fiscal period, profile, source channel ID, archived-on date.
2. **Inventory table** — filename, purpose, source message ID + jump URL, byte size, sha256. Use a Markdown table, not prose.
3. **Markdown copies section** — bullet list of the `.md` siblings.
4. **Related records** — pointers to OpenViking URIs, existing profile files, `~/.hermes/cases/...` that overlap or are upstream.
5. **Handling note** — flag sensitivity (tax, identity, salary, address data). Explicitly tell the reader **not** to paste raw content into public channels and **not** to commit the archive to a public GitHub repo.

If the archive includes any password-protected file, NEVER write the password into the README or the inventory index. The Markdown extracted copy and the SHA256 are enough for later reference.

### 7. Index in OpenViking

- Call `viking_add_resource` with `parent='viking://user/sachin/resources/<domain>/'` and `url=<archive-dir>`.
- Wait until `status='added'` then verify with `viking_search` for a distinctive query (e.g. one filename fragment). Expect `status: 'added'` plus an `.overview.md` per directory; that overview may take a few seconds to populate — a directory overview showing `[Directory overview is not ready]` is fine, the indexing itself succeeded.
- Add the OpenViking root URI (`viking://user/sachin/resources/<domain>/<period>`) into the README's "Related records" section and into memory **only** if it represents a durable fact future sessions will need (e.g. "FY2025-26 tax archive lives here"). Skip if it's a one-shot.

### 8. Confirm to the user

Reply with **3–5 bullets**, no preamble:
- Where the archive lives (absolute path).
- File count + total size if non-trivial.
- Where the Markdown copies live.
- OpenViking root URI.
- Sensitivity / handling callout.

## Pitfalls

1. **openpyxl read_only=True can silently drop data.** `openpyxl.load_workbook(fn, data_only=True, read_only=True)` plus a naive `iter_rows()` can return empty rows even when the sheet has thousands of cells. Always sanity-check with `ws.max_row`, `ws.max_column`, and a non-zero cell count first:
   ```python
   for ws in wb.worksheets:
       print(ws.title, ws.max_row, ws.max_column,
             sum(1 for row in ws.iter_rows() for c in row if c.value is not None))
   ```
   If iter is producing blanks, use explicit bounds:
   ```python
   from openpyxl.utils import range_boundaries
   min_c, min_r, max_c, max_r = range_boundaries(ws.calculate_dimension())
   for row in ws.iter_rows(min_row=min_r, max_row=max_r,
                           min_col=min_c, max_col=max_c, values_only=True):
       ...
   ```
   Same fix applies when emitting Markdown tables (escape pipes, embed `\n` as a space).

2. **`execute_code` is blocked in cron-style runs.** When in doubt, push any multi-step Python through `terminal` with a heredoc or single-call script. The `execute_code` tool refuses with "BLOCKED" if the session runs with cron-mode guards. Use `terminal` for downloads, `python3 -` heredocs for inline extraction.

3. **Discord CDN URLs include HMAC tokens (`?ex=...&is=...&hm=...`).** They expire. Once you've downloaded the file, the local copy is canonical — never re-fetch from the CDN URL during later sessions.

4. **Sensitive data leaks via inventory.** Do NOT log file contents in the channel after archiving. Do NOT echo salary numbers, PANs, Aadhaar fragments, addresses, account IDs, or any "the file says X" detail into a Discord reply — only the *metadata* (filename, size, sha256, location). The inventory README itself may stay rich because it lives in a private workspace, but the chat reply must stay metadata-only.

5. **Re-uploads of the same file.** Discord users (especially in long-lived tax/finance channels) re-upload the same file with the same name and size. Always dedupe by `filename + sha256`, not by message_id.

6. **`discord fetch_messages` returns newest-first.** Iterate from the message the user just sent, walking backwards with the `before` snowflake parameter until you either see the user's "starting point" message or hit the channel's natural origin. Don't try to fetch thousands — the user knows roughly when they started sharing.

7. **`viking_add_resource` returns `status: 'added'` immediately but `.overview.md` files show `[Directory overview is not ready]`** for some seconds. That's expected — the indexing succeeded; the overview is generated async. Don't retry-add.

8. **Profile scope.** Different Hermes profiles have different `workspace/` directories and different active OpenViking roots. The archive path **must** live under the active profile — never write to another profile's workspace without explicit user direction.

9. **Don't create a skill for one-off archives.** This skill covers the *class* (any channel-sourced archive task). If the user asks once and it's clearly a one-time thing, do the work, don't make a skill. Make the skill when the same workflow shows up again or when the user signals it's a recurring pattern ("every time I upload a doc to #X, ...").

10. **`himalaya attachment download --dir` is a false friend.** The flag is `-d / --downloads-dir`, not `--dir`. Use `--help` to confirm — trying `--dir` returns "unexpected argument" with no auto-suggestion that means anything on first read.

11. **Himalaya search query syntax is NOT Gmail-style.** `himalaya envelope list from:foo` fails with `found ':' expected space after 'from'`. Use whitespace-separated `key value` tokens (e.g. `from foo subject tax`). When scripting, fetch a broad page (`--page-size 500`) and filter the JSON in Python; don't try to compose a precise himalaya query string.

12. **Dedupe email-thread attachments by message ID + filename.** A single check-list template can be re-attached on every reply (e.g. CA sends the same `IT_Basic_Info_Request_sheet.xlsx` twice across the thread). Prefer the most recent attachment by `Date:` header for the same filename, and note the dropped earlier copy in the inventory README so the user can recover it if they want.

## Verification

After running this workflow, verify:
- `ls <archive-dir>` returns every original file plus `markdown/` plus `README.md`.
- `cat <archive-dir>/README.md` shows the inventory, source message IDs, and OpenViking link.
- `grep -c '^## Page\|^## Sheet' <archive-dir>/markdown/*.md` shows non-zero page/sheet counts for every source file except pure images.
- `viking_search query=<one distinctive filename fragment>` returns the indexed overview URI.

For the email-source variant, see the additional verification checklist in
`references/email-source-archive.md` — thread timeline presence,
outstanding-inputs section, and check that `ls` includes every `ATTACH`
that discovery flagged.
