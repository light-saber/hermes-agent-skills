# Linkup Setup

Linkup is a production-grade web search API for AI agents ([linkup.so](https://www.linkup.so)) — citation-backed results, deep search (find+scrape), and async research. Setup pattern established Jul 2026.

## When to use Linkup

- Default web search for agents (replaces/replaces built-in `web_search` when citations matter)
- Company research, news verification, LinkedIn profile lookup
- Any time the answer needs source URLs in the response

## Endpoints (from `~/.hermes/skills/linkup-search/SKILL.md`)

| Endpoint | Use |
|---|---|
| `/v1/search` (sync) | Default — `depth: fast`/`standard`/`deep`, `outputType: searchResults`/`sourcedAnswer`/`structured` |
| `/v1/research` (async) | Multi-source investigations, can run minutes — only when user explicitly wants exhaustive |
| `/v1/extract` (async, beta) | Bulk structured records from a known listing page |
| `/v1/fetch` | Read a known URL as clean Markdown |

REST base: `https://api.linkup.so`. Auth header: `Authorization: Bearer <LINKUP_API_KEY>` (Linkup uses `Bearer`, unlike Ultrahuman).

## Setup steps

```bash
# 1. Get API key from linkup.so dashboard (<user> has $50 credits)
# 2. Install the official Linkup skills
npx skills add LinkupPlatform/skills --yes --global \
  --skill linkup-search --skill linkup-fetch --skill linkup-research \
  --skill linkup-workflow --skill linkup-extract
# Skills land in ~/.agents/skills/ AND symlink into ~/.hermes/skills/

# 3. Persist the API key
echo 'export LINKUP_API_KEY="<your-key>"' >> ~/.bashrc

# 4. Verify
curl -sS -X POST "https://api.linkup.so/v1/search" \
  -H "Authorization: Bearer ***" \
  -H "Content-Type: application/json" \
  -d '{"q":"Bangalore weather today","depth":"fast","outputType":"sourcedAnswer"}'
# Should return JSON with `answer` and `sources[]` fields.
```

## Pitfalls

- **Skills install but `PromptScript` global install may report failed.** That's a warning — the skills still symlink to `~/.hermes/skills/` correctly. Verify with `ls ~/.hermes/skills/ | grep linkup`.
- **`npx skills add` is interactive by default.** Always pass `--yes` and the explicit `--skill <name>` flags for non-interactive use.
- **Don't waste credits with `depth: deep` when `standard` suffices.** `deep` finds a URL then scrapes it — use only when discovery + scraping are both needed.
- **Skills auto-load when their description triggers match** — they're now preferred over the built-in `web_search` for citation-backed results.

## Cost

<user> has $50 in credits (Jul 2026). Pricing per Linkup docs — `fast` is cheapest, `deep` and `research` are most expensive. Monitor usage in the Linkup dashboard.

## See also

- `~/.hermes/skills/linkup-search/SKILL.md` — full Linkup Search API usage rules
- `~/.hermes/skills/linkup-fetch/SKILL.md` — fetch a known URL
- `~/.hermes/skills/linkup-research/SKILL.md` — async research endpoint
- `~/.hermes/skills/linkup-workflow/SKILL.md` — workflow patterns and 18 ready-made recipes