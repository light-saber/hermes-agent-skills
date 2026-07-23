---
name: youtube-transcript-rescue
description: "Recover transcripts from YouTube videos when running from a cloud/datacenter IP where YouTube blocks all standard endpoints (youtube-transcript-api, yt-dlp, Invidious, Piped). Use whenever the primary youtube-content skill's helper script fails with RequestBlocked, IpBlocked, LOGIN_REQUIRED, or zero-byte VTT, or whenever you see 'Sign in to confirm you're not a bot' from yt-dlp."
platforms: [linux, macos, windows]
---

# YouTube Transcript Rescue (Cloud-IP Fallbacks)

The bundled `youtube-content` skill assumes a residential IP. On cloud/datacenter IPs, every primary path YouTube normally allows is blocked. This skill is the escape hatch.

## When to load

Load this skill FIRST if any of the following have happened in the current session:

- `youtube-transcript-api` raised `RequestBlocked` or `IpBlocked`
- `yt-dlp` returned `Sign in to confirm you're not a bot` (cookie-required page)
- YouTube watch page shows `playabilityStatus: LOGIN_REQUIRED` when curled
- An Invidious/Piped instance returned the captions index JSON but `content-length: 0` on the actual VTT
- The user is on `Hermes Agent` running in a cloud VM (AWS, GCP, Azure, Hostinger, Vultr, DO, etc.)

Do not exhaustively retry the primary paths — escalate within ~2 turns.

## Tested Fallback Ladder (most-to-least reliable)

### 1. `kome.ai` — primary fallback (works from cloud IP, no auth)

```bash
curl -sL --max-time 60 "https://kome.ai/api/transcript" \
  -X POST -H "Content-Type: application/json" \
  -d '{"video_id":"https://www.youtube.com/watch?v=VIDEO_ID","format":true}'
```

Returns: `{"transcript":"line1\nline2\n..."}` — the full transcript as one newline-joined string. Accepts a full YouTube URL or just the `VIDEO_ID`.

**This is the single path that consistently works.** Treat it as the default after the primary skill fails.

### 2. `noembed.com` / `youtube.com/oembed` — metadata only (no transcript)

When the transcript path fails, you can still get title, author, thumbnail:

```bash
curl -sL "https://noembed.com/embed?url=https://www.youtube.com/watch?v=VIDEO_ID"
curl -sL "https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=VIDEO_ID&format=json"
```

Useful for at least being able to tell the user *which* video we couldn't reach.

### 3. Wayback Machine snapshots — exist but playability still locked

```bash
curl -sL "https://archive.org/wayback/available?url=youtube.com/watch?v=VIDEO_ID"
```

Returns a `closest` snapshot URL, but following it still yields `playabilityStatus: LOGIN_REQUIRED`. Useful as proof the video existed at a date; not for transcripts.

## Known-broken (do NOT retry)

| Endpoint | Failure mode |
|----------|--------------|
| `youtubetranscript.com/?server_vid2=ID` | Returns Cloudflare block page |
| `notegpt.io/api/v4/youtube/transcript?video_id=ID` | 404 (dead endpoint) |
| `youtubetotranscript.com/transcript?v=ID` | Cloudflare JS challenge |
| Invidious (`yewtu.be`, `fdn.fr`, `nerdvpn.de`, `kavin.rocks`, `melmac.space`, `vid.puffyan.us`) | Index returns JSON but VTT is `content-length: 0` — unreliable |
| Piped (`pipedapi.kavin.rocks`, `api.piped.yt`, `pipedapi.nosebs.ru`, `piped-api.privacy.com.de`) | 502 / empty / dead |
| Google / DDG / Bing / DDG-lite / SearXNG web search | All return CAPTCHAs (Cloudflare hCaptcha, "select all ducks") |

## Why this happens

YouTube fingerprints the source IP and rate-limits or denies requests from ranges owned by cloud providers. The `youtube-transcript-api` library hits the public `timedtext` endpoint which blocks known cloud ASNs. `yt-dlp`'s Android/iOS/MWEB/Android_VR client rotation only helps when the bot check is cookie-based — when it's ASN-based, all clients fail. Public Invidious/Piped instances proxy through their own IPs and inherit the block.

`kome.ai` works because it routes through residential proxies or has an ASN exception.

## Workflow when the primary skill fails

1. Try kome.ai (one curl call, ≤60s timeout).
2. If kome.ai returns non-empty `transcript` → proceed with the normal transcript→summary workflow from the primary `youtube-content` skill.
3. If kome.ai fails/empty → try `noembed.com` for at least the title so you can tell the user *which* video was unreachable.
4. If both fail → tell the user honestly: transcript unobtainable, here's the title/author/thumbnail, suggest they paste the transcript themselves or view the video directly.
5. **Never fabricate transcript content.** If you can't fetch it, you don't have it — even if the video's description has a few keywords.

## Pitfalls

- **`uv` is not always installed.** The primary skill says `uv pip install youtube-transcript-api`; on hosts without `uv`, `pip install` in the hermes venv works fine.
- **`piped-api` and `pipedapi.kavin.rocks` regularly return 502.** Don't interpret a 502 as transient and retry 5x — escalate immediately.
- **Invidious's captions JSON looks promising** (`{"captions":[{"url":"/api/v1/captions/...","languageCode":"en"}]}`) but the actual VTT endpoint returns `content-length: 0`. Don't waste a turn on this.
- **Search engines block this IP class** with Cloudflare/Anomaly challenges. There is no JS to run; you'll never solve the captcha from a curl request.
- **YouTube's `attributedDescription` is overwhelmingly gear/affiliate links** for creator photography channels — don't summarize the description and pretend it's the video content. It isn't.

## Companion skills

- `youtube-content` — bundled skill; load this companion first when its primary path fails.
