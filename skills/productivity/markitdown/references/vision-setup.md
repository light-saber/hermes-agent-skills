# Vision Toolset — Setup & Diagnostic

## Current State (2026-06-26)

The `vision` toolset is **enabled** but **not functional** — no API key is configured.

```
hermes tools list | grep vision
✓ enabled  vision  👁️  Vision / Image Analysis   ← enabled
```

Yet any vision call returns no result — the auxiliary provider has no credentials.

## Diagnostic Checklist

```bash
# 1. Is vision enabled?
hermes tools list | grep vision

# 2. Is an API key present in .env?
grep -iE "OPENROUTER_API_KEY|GOOGLE_API_KEY|GEMINI_API_KEY" ~/.hermes/.env

# 3. Check .env for commented keys
cat ~/.hermes/.env | grep -iE "OPENROUTER|GOOGLE" | grep -v "^#"
```

## Providers & Keys

| Provider | Key env var | Free tier | Signup |
|----------|-------------|-----------|--------|
| OpenRouter | `OPENROUTER_API_KEY` | ~$5 free credits | https://openrouter.ai/keys |
| Google Gemini | `GOOGLE_API_KEY` | Yes (1M chars/month) | https://aistudio.google.com/app/apikey |
| Anthropic direct | `ANTHROPIC_API_KEY` | No | https://console.anthropic.com/ |

**Recommended: OpenRouter** — one key gives access to Claude, GPT-4o, Gemini, and many vision models.

## To Enable Vision

```bash
# 1. Get a key from the provider
# 2. Edit ~/.hermes/.env and add:
OPENROUTER_API_KEY=sk-or-...   # OR
GOOGLE_API_KEY=AIza...          # OR
ANTHROPIC_API_KEY=sk-ant-...

# 3. Optionally configure auxiliary.vision explicitly (defaults to auto):
#    hermes config set auxiliary.vision.provider openrouter
#    hermes config set auxiliary.vision.model google/gemini-2.0-flash-exp

# 4. Start a new session — tools are read at startup, not mid-session
```

## Models Available (via OpenRouter)

Vision-capable models on OpenRouter include:
- `anthropic/claude-3.5-sonnet` — best quality
- `openai/gpt-4o` — fast, good
- `google/gemini-2.0-flash-exp` — free tier eligible

## If Vision Is Still Unavailable

If after adding a key the vision toolset still doesn't work, check:
```bash
hermes doctor
hermes tools list --verbose
```

Common fixes:
- Restart the gateway: `/restart` (Discord) or restart the `hermes` process (CLI)
- Tool changes require a fresh session — `/reset` mid-conversation, or start a new `hermes` invocation
