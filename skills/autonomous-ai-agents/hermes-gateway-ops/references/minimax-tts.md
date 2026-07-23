# MiniMax Speech / TTS — Working Direct Integration

User's MiniMax "Plus" subscription includes speech (MiniMax Speech 2.8 per
subscription tier docs). Hermes Agent v0.18.2 does **not** ship a `minimax`
TTS provider — current `tts:` providers are: `edge`, `elevenlabs`, `openai`,
`gemini`, `xai`, `mistral`, `neutts`, `piper`.

This reference covers the **working direct API path** — bypassing Hermes's
provider list and calling MiniMax's T2A v2 endpoint straight from Python.

## Endpoint

```
POST https://api.minimax.io/v1/t2a_v2
Authorization: Bearer <MINIMAX_API_KEY>
Content-Type: application/json
```

**Note:** The endpoint is `/v1/t2a_v2`, NOT `/v1/text_to_speech`. Earlier
docs that named `/v1/text_to_speech` were wrong.

## Request body shape (verified working)

```json
{
  "model": "speech-2.8-hd",
  "text": "Hello world",
  "stream": false,
  "voice_setting": {
    "voice_id": "English_PassionateWarrior",
    "speed": 1.0,
    "vol": 1.0,
    "pitch": 0
  },
  "audio_setting": {
    "sample_rate": 32000,
    "bitrate": 128000,
    "format": "mp3",
    "channel": 1
  },
  "language_boost": "auto"
}
```

Key corrections from earlier doc:
- Voice goes under `voice_setting.voice_id`, NOT a top-level `voice` field
- `audio_setting` is nested, with required `channel` field
- `language_boost` defaults to null; setting `"auto"` lets the model detect

## Auth

`Authorization: Bearer <key>` works directly once you have a real API key.
Earlier docs that claimed "auth from Hermes secret store" were wrong — the
gateway's encrypted pool only matters for *text generation*. For TTS direct
calls, store the key in a regular file with restrictive permissions:

```bash
mkdir -p ~/.hermes/auth
echo "sk-cp-..." > ~/.hermes/auth/minimax_tts.token
chmod 600 ~/.hermes/auth/minimax_tts.token
```

API keys for MiniMax Coding Plan start with `sk-cp-` (e.g. `sk-cp-pxcQmy-...`).
Plain `Bearer` auth works.

## Response shape

The T2A v2 endpoint returns JSON with hex-encoded audio:

```json
{
  "data": {
    "audio": "<hex-encoded MP3/WAV bytes>",
    "status": 2
  },
  "extra_info": {
    "audio_length": 11124,
    "audio_sample_rate": 32000,
    "audio_size": 179926,
    "bitrate": 128000,
    "word_count": 163,
    "audio_format": "mp3",
    "audio_channel": 1
  },
  "trace_id": "01b8bf9bb7433cc75c18eee6cfa8fe21",
  "base_resp": {"status_code": 0, "status_msg": "success"}
}
```

**Decode:** `bytes.fromhex(response["data"]["audio"])` gives raw MP3 bytes.

**Errors:** `base_resp.status_code != 0` means the request failed. Common:
- `1004`: "login fail" — bad API key
- `invalid params, empty field`: missing required nested field (usually
  `voice_setting.voice_id` or `audio_setting.channel`)

## Working client

`~/.hermes/scripts/minimax_tts.py` is the canonical implementation.
Verified outputs: 72KB MP3 at 128kbps/32kHz/mono for ~5s of speech;
266KB for ~17s.

```bash
python3 ~/.hermes/scripts/minimax_tts.py "Your text" \
  --voice English_PassionateWarrior \
  --out /tmp/out.mp3
python3 ~/.hermes/scripts/minimax_tts.py --list-voices
```

## Discord / Telegram delivery — the desktop vs iPhone fix

**The non-obvious bit:** Discord desktop is finicky about how Opus voice
messages are delivered. Symptoms:

- File exists, valid MP3, audio plays locally in `ffplay`
- iPhone Discord app: plays inline as voice message ✅
- Desktop Discord: shows file attachment, won't autoplay or play inline ❌

**Root cause:** Discord desktop looks at the filename + content type + size
to decide whether to render an inline voice-message bubble vs a generic
file attachment. The trigger is the literal filename `voice-message.ogg`
with Opus codec at ~64kbps.

**Fix:** Convert and rename:

```bash
ffmpeg -i out.mp3 \
  -c:a libopus -b:a 64k -application voip \
  -ar 48000 -ac 1 \
  -map_metadata -1 \
  ~/.hermes/audio_cache/voice-message.ogg
```

Then deliver via Hermes's audio cache path (or upload through `discord-post`).
The filename `voice-message.ogg` is the magic key — Discord recognizes it
and renders the inline player. Don't use `out.ogg` or `tts_*.ogg`.

**Working pattern (end-to-end):**

1. Source: MP3 from MiniMax (`~/.hermes/scripts/minimax_tts.py`)
2. Convert: ffmpeg → Opus 64kbps / 48kHz / mono / no metadata
3. Drop at: `~/.hermes/audio_cache/voice-message.ogg`
4. Deliver: Hermes routes this through the voice-message UI on all clients

**Why it works:** Hermes's Discord platform adapter specifically checks for
the filename `voice-message.ogg` and uses Discord's voice-message attachment
flags. Other filenames get sent as regular files — desktop shows them but
won't autoplay. This was reverse-engineered by comparing the working
`weather_edge.mp3` audio from a prior cron (filename + codec matched the
voice-message convention) against the failing MiniMax attempt (filename
`bangalore_weather.mp3`, MP3 128kbps with ID3 tag, generic attachment).

## Voices (verified)

Run `python3 minimax_tts.py --list-voices`. English voices:

- `English_PassionateWarrior` (male, energetic — good for news/weather)
- `English_Graceful_Lady` (female, polished)
- `English_Trustworth_Man` (male, neutral)
- `English_Comedian` (male, expressive)
- `English_Sentimental_Man` (male, warm)
- `English_Insightful_Speacker` (typo in original API — note misspelling)
- `English_Generous_Leader` (male, authoritative)
- `English_Reserved_Youth` (male, calm)
- `English_Playful_Spirit` (gender-neutral, lively)
- `English_Passionate_Woman` (female, energetic)

## Models

- `speech-2.8-hd` (default, highest quality)
- `speech-2.8-turbo` (faster, cheaper)
- `speech-2.6-hd`, `speech-2.6-turbo` (older)
- `speech-02-hd`, `speech-02-turbo` (older still)
- `speech-01-hd`, `speech-01-turbo` (legacy)

## Volume / Quota

MiniMax Token Plan Subscription bundles speech quota with text/image quota.
Check balance at https://platform.minimax.io/user-center/billing.

## See also

- `skill:ultrahuman-insights` — recovery-window cron prompt pattern
  (suppressing low-active warnings during injury/illness)
- `skill:discord-post` — general Discord delivery patterns
- `skill:hermes-gateway-ops` — gateway update + restart workflow