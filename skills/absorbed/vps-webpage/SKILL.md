---
name: vps-webpage
description: Serve static HTML on VPS without touching existing nginx/sites. Python http.server on a clean port.
category: software-development
---

# VPS Static Webpage — Serve Without Touching Existing Sites

## When to Load
User wants to: serve or expose a static HTML page on a VPS (Hostinger or similar), without modifying existing nginx/apache configs or touching other hosted sites.

---

## Core Workflow

### Step 1 — Identify the constraint
If user says "don't touch X site" or "just give me the link, I'll open it":
- **Do not touch** existing nginx configs, site-enabled directories, or running services
- **Pick a new port** the user specifies (e.g. 8081)
- Never assume nginx is the right tool — Python simple HTTP server is sufficient and non-invasive

### Step 2 — Write the HTML
- Output path: `/var/www/<project-name>/index.html`
- Use `write_file` tool (writes to absolute path, auto-creates parent dirs)

### Step 3 — Serve on the specified port
```bash
# Kill any existing server on that port first
pkill -f "http.server <PORT>" 2>/dev/null

# Start Python simple HTTP server (background)
cd /var/www/<project-name> && python3 -m http.server <PORT>
```
- Use `background=true` so it stays alive
- No sudo, no nginx reload, no config changes
- User opens `http://<VPS_PUBLIC_IP>:<PORT>` directly

### Step 4 — Verify
```bash
curl -s --max-time 3 http://localhost:<PORT>/ | head -3
```

---

## Pitfalls

### Do NOT modify existing nginx configs
- Even if nginx is already running on port 80
- User explicitly said "don't touch X" = hard constraint
- Only exception: user explicitly asks for nginx config

### Python HTTP server is fine for static files
- No PHP, no database, no backend needed = use the simplest tool
- Not hardened for production traffic — that's intentional (user serves it themselves)

### Large HTML files — use /tmp scripts for surgical edits
- When editing a large HTML file (e.g. 1700-line stock screener page) with complex string replacement:
  1. Write the Python script to `/tmp/fix.py` using `write_file`
  2. Run it with `python3 /tmp/fix.py` via `terminal`
  3. Do NOT use `patch` for multi-line or non-unique replacements in HTML — it will fail with "multiple matches" or silent mismatches
- `patch` tool is fine for unique, exact old_string matches — but HTML rarely has those
- When searching for patterns in HTML, use bytes (`content.find(b'pattern')`) not string search — the file may contain the string in a different context than expected

### On Hostinger VPS specifically
- VPS is localhost — no SSH needed from the VPS to itself
- nginx may or may not be installed — check first before assuming
- VPS public IP: `145.223.23.96` (confirm with `curl -s ifconfig.me`)

### execute_code tool fails with "Could not determine home directory" on this VPS
- `execute_code` uses an OpenAI-compatible API that calls `os.path.expanduser("~")` internally
- If `$HOME` is unset or the home directory doesn't exist, it fails on ANY Python script
- **Workaround**: write the script to `/tmp/<filename>.py` using `write_file`, then run it with `python3 /tmp/<filename>.py`
- This bypasses the home directory issue entirely
- **Do NOT** try to use `execute_code` for file manipulation or string replacement on this VPS — use `write_file` + `terminal` instead

---

## Referenced Projects
- `stock-screener-option-a/` — Option A enhanced screener (GitHub: light-saber/stock-screener-option-a)
- `stock-screener-option-b/` — Option B monthly pipeline (GitHub: light-saber/stock-screener-option-b)
- Live at: `http://145.223.23.96:8081` (stock screener comparison page)
