---
name: gbrain
description: Install, configure, and operate gbrain (Garry Tan's personal knowledge brain) as durable memory layer for Hermes/OpenClaw agents. Covers API key verification, PGLite init, search modes, skill installation, and troubleshooting.
version: 0.1.0
author: Hermes/Momo
metadata:
  hermes.tags: [Memory, Knowledge-Graph, RAG, Hermes-Tooling]
  hermes.category: autonomous-ai-agents
---

# gbrain — Personal Knowledge Brain for Agent Memory

[gbrain](https://github.com/garrytan/gbrain) by Garry Tan is a Postgres-native personal knowledge brain with hybrid RAG search. It stores pages, entities, companies, people — and answers questions with citations via `gbrain think`.

## When to Use

- User wants persistent cross-session memory for an agent (portfolio thesis, work context, meeting notes)
- Buildathon "Outline First" project needs durable memory layer under Convex session store
- User asks "what did I read about X?", "why do I hold stock Y?", "what's my position on Z?"
- Gap analysis: `gbrain think "what's my actual midcap exposure vs what I think it is?"`

## Installation (v0.42+)

### Prerequisites
```bash
# Bun required (canonical path — npm install -g bun also works)
curl -fsSL https://bun.sh/install | bash
export PATH="$HOME/.bun/bin:$PATH"
bun install -g github:garrytan/gbrain
gbrain --version  # confirm
```

### Init with PGLite (local, zero-config)
```bash
export PATH="$HOME/.bun/bin:$PATH"
gbrain init --pglite
```

**IMPORTANT — search mode choice:** After `gbrain init --pglite`, gbrain prints a cost matrix (conservative / balanced / tokenmax) with 25x cost spread. MUST relay this matrix to the user and confirm their choice before continuing. Default is `tokenmax` (preserves v0.31.x retrieval shape).

### API Key Configuration

gbrain auto-detects provider from env vars. Supported embedding providers (from `gbrain docs/integrations/embedding-providers.md`):

| Provider | Env Var | Model | Notes |
|----------|---------|-------|-------|
| MiniMax | `MINIMAX_API_KEY` | `embo-01` (1536d) | JWT format key (eyJh...), NOT sk- format |
| OpenRouter | `OPENROUTER_API_KEY` | varies | Embeddings NOT supported on all key tiers |
| Ollama (local) | none | `nomic-embed-text` (768d) | Free, runs locally |
| Cohere | `COHERE_API_KEY` | `embed-english-v3.0` | Free tier 1K/mo |
| OpenAI | `OPENAI_API_KEY` | `text-embedding-3-large` | sk-api-... format |

#### Key Verification Protocol (CRITICAL)

**Before configuring, always test the key at the actual provider endpoint:**

```bash
# MiniMax (JWT eyJh... format) — test at api.minimax.chat
KEY="your_key"; curl -s "https://api.minimax.chat/v1/embeddings" \
  -H "Authorization: Bearer $KEY" \
  -H "Content-Type: application/json" \
  -d '{"input":"hello","model":"embo-01"}' | python3 -c "import json,sys; d=json.load(sys.stdin); print('works' if 'data' in d else d)"

# OpenAI / OpenRouter (sk-api-... format) — test at openrouter
KEY="sk-api-..."; curl -s "https://openrouter.ai/api/v1/models" \
  -H "Authorization: Bearer $KEY" | python3 -c "import json,sys; d=json.load(sys.stdin); print('works, models:', len(d.get('data',[])))"
```

**MiniMax key formats — KNOW THE DIFFERENCE:**

1. **JWT API Key** (what gbrain needs): `eyJh...` — from platform.minimaxi.com → API Keys → Create API Key
2. **Subscription Key** (`sk-cp-...`): For Token Plan web UI billing — **CANNOT be used for programmatic API calls**. This was the bug — user showed a MiniMax subscription key screenshot; it cannot authenticate to `api.minimax.chat`.

If only a Subscription Key is available and MiniMax is required:
- Get a separate API Key from platform.minimaxi.com → API Keys (eyJh format)

If MiniMax is unavailable, cheapest functional path:
```bash
# Ollama — free local embeddings
curl -fsSL https://ollama.com/install.sh | sh
ollama pull nomic-embed-text

# Then configure gbrain
gbrain config set embedding_model ollama:nomic-embed-text
```

### Post-Init Steps

1. **Confirm search mode** with user (conservative/balanced/tokenmax)
2. **Install recommended skills** (ask user first):
   ```bash
   gbrain skillpack scaffold --all   # installs 9 skills
   ```
3. **Install GStack** (optional, for coding skills):
   ```bash
   git clone https://github.com/garrytan/gstack.git ~/.claude/skills/gstack
   cd ~/.claude/skills/gstack && ./setup
   ```
4. **Verify with doctor:**
   ```bash
   gbrain doctor
   ```

## Key Commands

```bash
gbrain init --pglite              # initialize local brain
gbrain config set search.mode tokenmax  # set search mode
gbrain import <dir>               # ingest markdown directory
gbrain think "question"           # synthesized answer with gap analysis
gbrain search "query"             # raw hybrid retrieval
gbrain skillpack scaffold --all   # install all recommended skills
gbrain doctor                     # health check
gbrain providers list             # show available embedding providers
```

## Brain Location
- Local PGLite: `~/.gbrain/brain.pglite`
- Config: `~/.gbrain/` directory

## Schema Packs (v0.40+)
Flexible taxonomy for different entity types:
- `gbrain-base-v2` (default)
- Custom packs for person/company/meeting/deal schemas

## Integration with Hermes
gbrain can serve as the durable memory layer under Convex for the Buildathon "Outline First" project. Convex persists session state; gbrain persists the broader knowledge graph. Schema pack `document → section → highlight` supports SQ3R workflow.

## Troubleshooting

- **`gbrain doctor --fix`**: auto-remediation for common issues
- **`gbrain apply-migrations --yes`**: manual schema migration
- **Embedding dimension mismatch**: `gbrain doctor` prints exact repair command
- **Key auth fails**: verify key format matches provider requirements (see Key Verification Protocol above)
