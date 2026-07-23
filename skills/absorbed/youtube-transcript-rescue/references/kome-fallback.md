# kome.ai fallback — copy/paste templates

## Basic curl

```bash
curl -sL --max-time 60 "https://kome.ai/api/transcript" \
  -X POST -H "Content-Type: application/json" \
  -d '{"video_id":"https://www.youtube.com/watch?v=VIDEO_ID","format":true}'
```

## With video ID only (also works)

```bash
curl -sL --max-time 60 "https://kome.ai/api/transcript" \
  -X POST -H "Content-Type: application/json" \
  -d '{"video_id":"VIDEO_ID","format":true}'
```

## Response shape

```json
{
  "transcript": "line1\nline2\nline3\n..."
}
```

The `transcript` field is a single string with `\n` separators between utterances. No timestamps, no confidence scores, no speaker labels. Plain auto-generated English caption text.

## Python parser

```python
import json, urllib.request

req = urllib.request.Request(
    "https://kome.ai/api/transcript",
    data=json.dumps({
        "video_id": "https://www.youtube.com/watch?v=VIDEO_ID",
        "format": True
    }).encode(),
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(req, timeout=60) as r:
    data = json.load(r)
transcript = data["transcript"]
lines = [s.strip() for s in transcript.split("\n") if s.strip()]
text = " ".join(lines)  # one long paragraph for summarization
```

## Known facts (verified 2026-07-11 on ripzxwM7CwE, an owl-photography video)

- Worked end-to-end from a Hostinger cloud VM (ASN blocked by YouTube directly).
- Returned the full ~18 KB transcript in a single response; no pagination needed.
- Did NOT require any cookies, auth header, or JS execution.
- Returned content language is auto-detected English (en).
- The endpoint does not appear to rate-limit aggressively on the free path, but add `--max-time 60` and retry once on timeout.

## When to retry vs. give up

- Empty `transcript` field → retry once after 5s.
- HTTP 5xx → retry once.
- HTTP 4xx (400/403) → don't retry; the request format is wrong or the endpoint is now blocking.
- Network timeout → retry once with a longer timeout (120s); if still failing, fall back to noembed + tell the user.
