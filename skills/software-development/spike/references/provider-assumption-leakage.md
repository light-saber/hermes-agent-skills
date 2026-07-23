# Spike Pitfalls: Provider Assumption Leakage

When forking a codebase that was built around **one health/IoT/auth provider** and adding a new provider (e.g., adding Ultrahuman to an app built for Fitbit, or adding Google Calendar to an app built for Outlook), the new provider's data path can be **completely correct** while the UI still shows the old provider's branding everywhere.

This is **provider assumption leakage**: hardcoded strings, fallback chains, images, and config that assume the original provider. The data layer was patched but the UI layer wasn't audited.

## The Audit Checklist

After adding a new provider, grep for the **original provider's name** across the entire codebase and check each hit:

```
source === 'fitbit'  or  provider === 'fitbit'  or  /fitbit/i
source === 'google-health'  or  provider === 'google-health'
```

### What to check in every file that matches:

| Layer | What to look for | Example |
|-------|-----------------|---------|
| **Normalizer** | Fallback strings for device name, profile name | `'Fitbit'` as default device name |
| **UI Components** | Hardcoded source-name switch statements | `provider === 'fitbit-legacy' ? 'Fitbit legacy' : 'Google Health'` — missing new provider branch |
| **UI Components** | Hardcoded images or icons | `<img src="/fitbit-air.png">` with no conditional |
| **Styles/CSS** | Provider-specific visuals | `.fitbit-badge`, `#fitbit-device-card` |
| **Types** | `source` union type not updated | `source: 'fitbit' \| 'google-health'` missing new variant |
| **Config/status** | Connection status labels | `'Connected to Fitbit'` with no provider variable |
| **Strings/copy** | Button labels, toast messages | `"Sync with Fitbit"` when provider is configurable |

## The Pattern

The bug in this session:
```
normalize.ts:   device.name = device.deviceVersion ?? device.type ?? 'Fitbit'  ← hardcoded fallback
Views.tsx:      sourceName = provider === 'fitbit-legacy' ? 'Fitbit legacy' : 'Google Health'  ← missing 'ultrahuman' branch
Views.tsx:      <img src="/fitbit-air.png">  ← hardcoded image, no conditional
```

The normalizer `translateUltrahuman()` was correct and returned `devices: []`. But `device` was `null`, triggering the hardcoded `'Fitbit'` fallback. The UI never saw an empty device list — it saw "Fitbit" before it even looked at the device array.

## Rule

When adding a new provider to an existing multi-provider app:

1. **Audit strings first** — grep for hardcoded provider names before writing any new code
2. **Update the union type** — `DataSource`, `HealthProvider`, etc. get the new variant immediately
3. **Add UI branch for every switch** — every `provider === 'X' ? 'X label' : 'Y label'` needs the new provider
4. **Make images conditional** — never hardcode a provider-specific asset without a conditional
5. **Test the empty-device path** — if the new provider returns `devices: []`, verify the UI handles it gracefully with correct branding

##来源

From fixing the OpenFit → OpenFit-Ultrahuman fork (June 2026). Ultrahuman ring data was correct; device card showed "Fitbit" because the normalizer fell through to the hardcoded default.
