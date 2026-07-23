---
name: hermes-gateway-ops
description: "Hermes gateway operations, platform maintenance, and troubleshooting — update workflows, restart patterns, Photon/iMessage sidecar, and OpenViking memory server management."
version: 1.1.0
author: agent
platforms: [linux, macos]
---

# Hermes Gateway Ops

Gateway-level operations that require managing processes outside the running gateway session — updates, restarts, sidecar troubleshooting, and memory server ops.

## Gateway Update + Restart Pattern

When `hermes update` succeeds but the gateway still runs the old version (common symptom: gateway health shows old version while `pip show hermes-agent` shows new CLI):

**Step 1 — Verify the version mismatch:**
```bash
curl -s http://localhost:1933/health
# "version": "0.4.4" — this is OpenViking SERVER version (what's running)
pip show hermes-agent | grep Version
# 0.18.0 — CLI version; if newer than server's, update is staged
```

**Step 2 — Restart from a separate shell:**
```bash
systemctl --user restart hermes-gateway
```
`hermes gateway restart` from inside the gateway fails with: `Blocked: cannot restart or stop the gateway from inside the gateway process` — the running agent session holds the gateway open.

**Key insight:** The gateway PID in `hermes gateway status` (from a separate shell) tells you if it's the old process. The new gateway gets a fresh PID after restart.

**Why this matters:** Plugins (Photon sidecar, OpenViking server) are loaded by the gateway process at startup, not at CLI install time. `hermes update` bumps the CLI + Python venv, but the running gateway has the old code in memory until restarted.

## Gateway Restart From Inside the Gateway

**NEVER run `hermes gateway restart` or `kill` the gateway PID from inside the gateway process.**

The gateway spawns child processes (Photon sidecar, OpenViking server) that receive SIGTERM before they can cleanly shut down. The self-termination pattern (`gateway.run: gateway would kill this command before it could complete`) blocks it.

**Always restart from a separate shell:**
```bash
hermes gateway restart
# or
systemctl --user restart hermes-gateway
```

## Photon iMessage Sidecar

### Architecture

The Photon sidecar is a Node.js process (`/usr/local/lib/hermes-agent/plugins/platforms/photon/sidecar/index.mjs`) that bridges Hermes to Photon's iMessage service via `spectrum-ts` SDK. It's spawned by the Python gateway adapter as a child process.

Key paths:
- Sidecar code: `/usr/local/lib/hermes-agent/plugins/platforms/photon/sidecar/`
- `@spectrum-ts/imessage`: `.../node_modules/@spectrum-ts/imessage/`
- Patch script: `patch-spectrum-mixed-attachments.mjs` (postinstall hook)

### Troubleshooting: Missing `@spectrum-ts/imessage`

**Error signature:**
```
@Spectrum-ts/imessage dist not found: .../node_modules/@spectrum-ts/imessage/dist
photon-sidecar: spectrum mixed attachment patch failed
WARNING hermes_plugins.photon_platform.adapter: [photon] failed to apply Spectrum mixed attachment patch
```

**Fix:** Install the missing package:
```bash
cd /usr/local/lib/hermes-agent/plugins/platforms/photon/sidecar
npm install @spectrum-ts/imessage
```

This is a dependency of `spectrum-ts` v8.x that moved to a scoped package but isn't auto-installed.

### Troubleshooting: Patch Fails on Modern spectrum-ts

**Error signature:**
```
expected exactly one rebuild text capture match, found 0
photon-sidecar: spectrum mixed attachment patch failed
```

**Root cause:** The patch script has hardcoded string anchors from spectrum-ts v5.x that don't exist in v8.x (`@spectrum-ts/imessage` v8+). The new version already handles mixed text+attachments via `toOrderedParts()` — no patch needed.

**Fix:** Update `patch-spectrum-mixed-attachments.mjs` to detect v8.x and skip:
```python
# Add at start of patchSpectrumTs():
if isModernSpectrum(root):
    return { patched: False, reason: "modern spectrum-ts 8.x — toOrderedParts handles mixed text+attachments natively" }

def isModernSpectrum(root):
    pkg = path.join(root, "node_modules", "@spectrum-ts", "imessage", "package.json")
    version = JSON.parse(fs.readFileSync(pkg)).version
    return int(version.split(".")[0]) >= 8
```

Then verify:
```bash
cd /usr/local/lib/hermes-agent/plugins/platforms/photon/sidecar
node patch-spectrum-mixed-attachments.mjs
# Expected: "photon-sidecar: spectrum mixed attachment patch ok"
npm install  # runs postinstall cleanly
```

### Verifying Photon Health

```bash
# Check sidecar process is running
ps aux | grep photon | grep -v grep

# Check sidecar HTTP port (auth required)
curl -s http://localhost:8789/healthz
# {"ok":false,"error":"unauthorized"} — means running and authed

# Check gateway logs for photon errors
journalctl --user -u hermes-gateway -n 100 --since "5 minutes ago" | grep -i photon
```

### Photon Sidecar Port

The sidecar listens on `localhost:8789` by default (set by `PHOTON_SIDECAR_PORT` env var). The gateway adapter proxies to it — you can't hit it directly without the auth token.

## OpenViking Memory Server

### Version Check

```bash
curl -s http://localhost:1933/health
# {"status":"ok","healthy":true,"version":"0.4.4",...}
```

The server version may lag behind `hermes-agent` CLI if the gateway hasn't been restarted after update.

### Session Commit Failures

**Error:** `OpenViking session commit failed: FAILED_PRECONDITION: Session ... has unresolved failed archive archive_001`

**Root cause:** An archive operation for that session failed previously (network blip, disk full, etc.) and left a `.failed.json` marker. The session won't commit again until the archive is resolved.

**Resolution options:**

1. **If the session is old/crashed:** The session no longer exists in the current OpenViking process (it was in-memory state from the dead gateway). Restart the gateway — the failed state died with the old process:
   ```bash
   systemctl --user restart hermes-gateway
   ```

2. **If the session still exists:** Find and delete the stale archive or session via the API:
   ```bash
   # List sessions
   curl -s http://localhost:1933/api/v1/sessions/
   # Delete stale session
   curl -s -X DELETE http://localhost:1933/api/v1/sessions/<session_id>
   ```

3. **Clear the failed archive marker directly:** If the archive directory exists in VikingFS storage, remove the `.failed.json` file from the archive directory.

**Note:** `hermes-agent` is bundled and cannot be patched. For Hermes-level ops patterns not covered here, load `skill:hermes-agent` which has the core CLI reference.

## Update Workflow — Always Check Available Versions First

**<user>'s explicit rule:** "When I ask you to update, you have to check." Never assume the installed version is the latest. Before reporting status or applying any update, verify against the package index:

```bash
pip index versions <package>     # for Python packages — shows INSTALLED vs LATEST
pip show <package> | grep Version
npm view <package> version       # for npm packages
```

Then compare `INSTALLED:` vs `LATEST:` from `pip index versions`. Only after confirming a real gap should you act.

**Common mistake:** Reporting "already on latest" after `pip show` without cross-checking PyPI. `pip show` only confirms what's currently installed — it never tells you what's available upstream.

## Cryptography Version Conflict (Hermes ↔ OpenViking)

When upgrading OpenViking ≥ 0.4.7, `pip install --upgrade openviking` pulls `cryptography` to 49.0.0, which breaks hermes-agent's CVE pin.

**Why:** `hermes-agent`'s `pyproject.toml` pins `cryptography==46.0.7` for CVEs (CVE-2026-39892, CVE-2026-34073). OpenViking 0.4.7+ requires `>=48.0.1`. This is a hard conflict — pick one side:

| Goal | Cryptography | Consequence |
|---|---|---|
| Hermes secure (CVE-pinned CLI) | `46.0.7` | OpenViking stuck at 0.4.4 |
| OpenViking current | `>=48.0.1` | hermes-agent running off its CVE pin |
| Pragmatic compromise | `48.0.1` | Satisfies both; smaller CVE risk gap |

**Decision rule:** Prefer the Hermes pin unless OpenViking upgrade is required for a specific bug. If you choose to override, pin to `48.0.1` and document the trade-off in the session.

```bash
pip install --upgrade openviking
pip install 'cryptography>=48.0.1,<49'   # pragmatic compromise
```

**Verify state after any upgrade:**
```bash
pip show cryptography | grep Version
pip show openviking | grep Version
```

## Ultrahuman API Auth Header Format

The Ultrahuman Partner API (`https://partner.ultrahuman.com/api/v1/metrics`) uses **raw token in Authorization header — NO `Bearer` prefix**:

```python
req = urllib.request.Request(url, headers={"Authorization": UH_PARTNER_TOKEN})
```

NOT `Authorization: Bearer <token>`. Using `Bearer` returns `401 Incorrect Personal API Token Provided`. Token does not expire — it's a long-lived partner JWT. See `skill:ultrahuman-insights` for the full fetch pattern.

## Restart Is Required After OpenViking / hermes-agent Updates

`pip install --upgrade openviking` (or `hermes-agent`) updates the Python venv but the **running gateway process** still has the old code in memory. Plugins (OpenViking server, Photon sidecar) loaded at gateway startup don't pick up the upgrade until restart.

**Symptom:** `pip show openviking` shows 0.4.7 but `curl http://localhost:1933/health` still reports `version: 0.4.4`.

**Fix:** Restart from a separate shell — `systemctl --user restart hermes-gateway`. Cannot be done from inside the running gateway session (see "Gateway Restart From Inside the Gateway" above).

## Cron Job Model Drift / Pin Skips

Hermes cron jobs that pin a specific model (e.g. `MiniMax-M3`) get auto-skipped with "Skipped to prevent unintended spend: global inference config drifted since this job was created (model 'MiniMax-M2.1' -> 'MiniMax-M3')". This fires whenever the global default model changes.

**Why it happens:** The scheduler compares the job's pinned `model` against the global default. If they differ and the job is unpinned, it's a budget guard — the system assumes drift = someone changed a setting and the cron should pause until a human reviews.

**<user>'s preference:** For recurring jobs (especially financial/stock crons and health crons), accept any MiniMax model — don't pin to a specific version. Drifting models shouldn't stop the job.

**Fix — clear the `model` field, keep `provider`:**
1. Edit `~/.hermes/cron/jobs.json` directly (the `cronjob update` tool rejects empty model/provider fields):
   ```bash
   cp ~/.hermes/cron/jobs.json ~/.hermes/cron/jobs.json.bak
   python3 -c "
   import json, time
   path = '/root/.hermes/cron/jobs.json'
   with open(path) as f: data = json.load(f)
   target_ids = {'JOB_ID_1', 'JOB_ID_2', ...}   # jobs to unpin
   for job in data['jobs']:
       if job.get('id') in target_ids:
           job['model'] = None   # inherit from global default
           # provider stays — keeps it on the right provider
   data['updated_at'] = time.strftime('%Y-%m-%dT%H:%M:%S+00:00', time.gmtime())
   with open(path, 'w') as f: json.dump(data, f, indent=2)
   "
   ```
2. To pin a single job back to a specific model, use the `cronjob` tool with non-empty `model` and `provider` fields.

**Verify:** `hermes cron list` (or `cronjob` tool `list` action) — the unpinned jobs should now show `model: null, provider: "minimax"`.

**When NOT to do this:** If a job deliberately needs reproducibility with a specific model version (e.g. a benchmark cron), keep the pin.

## Linkup Web Search API Setup

For citation-backed web search (replaces built-in `web_search` when sources matter), use Linkup. Full setup recipe in `references/linkup-setup.md` — covers `npx skills add LinkupPlatform/skills`, API key persistence in `~/.bashrc`, and a verified curl smoke test. <user> has $50 in Linkup credits (example) (Jul 2026).

## MiniMax Speech / TTS — Subscription Capability vs Hermes Wiring

User's MiniMax "Plus" subscription includes speech (Speech 2.8 per subscription tier docs), but Hermes Agent does **not** ship a `minimax` TTS provider as of v0.18.2.

**Current Hermes TTS providers** (from `~/.hermes/config.yaml` `tts:` block): `edge`, `elevenlabs`, `openai`, `gemini`, `xai`, `mistral`, `neutts`, `piper`. **Not `minimax`.**

If user asks "can you use MiniMax speech?" the answer is: model exists on platform + user has access via subscription, but Hermes does not currently route to it. The working direct-API workaround (endpoint `/v1/t2a_v2`, request shape, hex-encoded response, and the **Discord `voice-message.ogg` delivery trick** that fixes desktop vs iPhone playback divergence) is documented in `references/minimax-tts.md`. A standalone client lives at `~/.hermes/scripts/minimax_tts.py`.
