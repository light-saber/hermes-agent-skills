---
name: india-civic-data-sources
description: "Where to find authoritative + community data for Indian civic projects — pincode-to-constituency mappings, politician names, ward boundaries, public works tenders, voter rolls, government services. Load this when the user asks to build, debug, or extend any app that needs Indian government / civic / electoral / municipal data — constituency lookups, MP/MLA/councillor info, BBMP/MC ward polygons, public works tracking, Kppp tender scraping, Sakala grievance status, voter ID lookup, ration card data, etc. ALSO load proactively when the user asks 'how do I find data on Indian <X>' or 'where can I get <Y> data for India' — and during the planning stage of any civic-tool side project."
version: 1.0.0
author: hermes-agent
license: MIT
created_by: agent
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [india, civic, government, kppp, bbmp, eci, pincode, mla, mp, ward, data]
---

# Indian Civic / Government Data Sources

Where to find machine-readable data on Indian representatives, constituencies, wards, public works, and services. Captured from the NammaArea session (Jul 2026) and adjacent explorations. Use this as a starting point — every link / pattern below was actually used or attempted and the gotchas are documented.

**Critical disclaimer:** all of these are **imperfect**. Government data in India is fragmented across portals with inconsistent formats, frequent rename of endpoints, no API stability guarantee, and no SLA. Plan for scrapers to break and for hand-curated samples to drift. Always cite your source in the UI.

## When to load

- The user is planning or building a project that needs Indian civic / electoral / municipal data.
- The user asks "where do I find data on Indian X" or "how do I look up Y for an Indian address."
- A previous session was caught off-guard by data quality (e.g. wrong pincode-to-constituency mapping) — this is the prevention layer.
- During the planning stage of any Indian-government side project — load BEFORE writing the data files into the build brief.

## The five data classes

### 1. Pincode → geography

| Source | Endpoint / repo | Coverage | Format | CORS-friendly? |
|---|---|---|---|---|
| **India Post public API (postalpincode.in)** | `https://api.postalpincode.in/pincode/<pincode>` (GET, no auth, no key) | All 19,000+ Indian pincodes | JSON: array with `PostOffice[].Name`, `District`, `Division`, `Block`, `State` | ✅ Server returns CORS-permitting headers |
| **data.gov.in pincode/local-body directory** | `https://api.data.gov.in/resource/71818d1a-c114-46cb-aa9b-56ed70d4bc4a` (CSV/JSON, API key required) | ~2,000 rows per call (pagination needed); 19k+ total | CSV with `stateName, localBodyName, localBodyType, pincode` — does NOT have PC/AC columns | ❌ Likely no CORS; use via server-side fetch |
| **India Post official site** | `https://www.indiapost.gov.in/post-office-details-name?officename=<name>` | All post offices | HTML — needs scraping | ❌ |

**Reality check:** No public API has a clean **pincode → PC/AC** mapping for all India. Use `Apoorv-Khatri/Political-Map` (see class #2 below) for that.

**Gotcha — `560061` example:** `https://api.postalpincode.in/pincode/560061` returns TWO post offices: `Chikkalasandra` (non-delivery) and `Subramanyapura` (delivery). Both `Division: Bangalore South`, both `Block: Bangalore South`. Many pincodes return multiple offices — use the first or filter on `DeliveryStatus`.

### 2. Pincode → Parliament + Assembly constituency

| Source | Endpoint / repo | Coverage | Format | CORS-friendly? |
|---|---|---|---|---|
| **`Apoorv-Khatri/Political-Map`** (best public option) | `https://github.com/Apoorv-Khatri/Political-Map/blob/main/Political%20Map/pincode_political_map.dta` (Stata .dta file, 2.4MB) | 19,312 rows = all Indian pincodes | Stata; read via `pandas.read_stata()`. Columns: `pincode, district_name, state_name, assembly_code, assembly_name, parliament_code, parliament_name, state_code, district_code` | n/a (data file, not API) |
| **ECI Delimitation Order 2008** (authoritative but heavy) | `https://www.eci.gov.in/Documents/Delimitation/DelimitationofParliamentaryAssemblyConstituenciesOrder-2008(English).pdf` | Official law-of-India boundaries | PDF — many are scanned images, not text-extractable | ❌ |
| **Election Commission constituency pages** | `https://eci.gov.in/` (per-state listings) | Authoritative but per-constituency, not bulk | HTML | ❌ |

**Reality check:** The Apoorv-Khatri dataset is the ONLY public bulk source with this mapping. It is community-maintained, last-updated ~2020s, and may lag real-world boundary changes. **Always cite it in the UI** — never present it as authoritative.

**Gotcha — `560061`:** the dataset says `pc: Bangalore Rural, ac: Bangalore South (176)`. The user (who lives there) corrected: PC is Bangalore South. The dataset's Parliament-code boundaries sometimes disagree with the local recollection. When they conflict, **ask the user** before committing.

### 3. Politician names (MPs / MLAs / MLCs / corporators)

| Source | Endpoint / pattern | Coverage | Format | CORS-friendly? |
|---|---|---|---|---|
| **Wikipedia constituency pages** | `https://en.wikipedia.org/wiki/<AC_name>_Assembly_constituency` and `<PC_name>_Lok_Sabha_constituency` | Authoritative Incumbent + party | HTML | ❌ — use via server-side fetch or curl |
| **PRS Legislative Research** | `https://prsindia.org/` (per-MP/MLA pages) | High quality, includes attendance + questions | HTML | ❌ |
| **ADR / myneta.info** | `https://www.myneta.info/` (per-state, per-election) | Election affidavits — assets, criminal cases, education | HTML | ❌ |
| **Karnataka State Assembly (KLA)** | `https://kla.kar.nic.in/` | Per-MLA page with photo, constituency, contact | HTML | ❌ |
| **CEO Karnataka** | `https://ceo.karnataka.gov.in/304/_gallery_/en` (gallery of per-AC PDFs) | Per-AC PDF — has winning MLA name | PDF (often scanned images) | ❌ |

**Reality check:** No clean bulk JSON for current Indian MPs/MLAs. The closest is PRS or ADR, but each is per-person HTML pages. The pattern is: hit Wikipedia constituency page → extract `Incumbent` section + Party row.

**Gotcha — Karnataka case:** "Chikkaballapur" vs "Chikkballapur" double-k is a real dataset-vs-Wikipedia spelling mismatch. The dataset uses `Chikkballapur`, Wikipedia uses `Chikkaballapur`. Normalize before matching. The full verified URL table for all 32 Karnataka ACs + 5 PCs is in `references/recipes.md` Recipe #10 — build once, hardcode, don't regenerate from name patterns.

**Gotcha — Wikipedia URL variations for Karnataka ACs:** Some articles live at `<name>_Assembly_constituency`, others at `<name>,_Karnataka_Assembly_constituency`, others at `<name>_(Vidhana_Sabha_constituency)`. The robust pattern is to try up to 6 URL variants with `.replace(' ', '_')`, `.replace('(', '').replace(')', '')`, etc. — BUT this still fails silently on multi-dot names like `K.R.Pura` and `C.V. Raman Nagar`. See `references/recipes.md` Recipe #11 for the audit-pass pattern that catches silent failures. The rule: **never ship a politician-name dataset without a separate audit pass that re-fetches and diffs against the source.**

**Gotcha — PRS India data is JS-gated.** `prsindia.org` renders all MP attendance / MPLADS / MLA LAD funding data with JavaScript; curl returns an empty shell. Don't scrape-and-fail; don't fabricate numbers from memory. Render an honest empty state with a "see PRS" link, the user can click through. Full pattern: `references/recipes.md` Recipe #12.

**Gotcha — "Council suspended" pattern (BBMP-specific):** BBMP council has been dissolved since 2015; **there are no current elected BBMP corporators**. The honest UI treatment is to render "(Council suspended)" with a footnote — not invent names. Verify against the current Wikipedia BBMP article before assuming a council is or isn't active. Full pattern: `references/recipes.md` Recipe #13.

### 4. Ward / municipal boundaries (polygons)

| Source | Endpoint / repo | Coverage | Format | CORS-friendly? |
|---|---|---|---|---|
| **Datameet GitHub org** | `https://github.com/datameet` | Hyderabad, Bengaluru, Mumbai, Delhi ward boundaries | GeoJSON, varies in accuracy | n/a (files) |
| **`Dhruvupadhye/bengaluru-ward-boundary-map`** | `https://github.com/Dhruvupadhye/bengaluru-ward-boundary-map` | 198 post-2023 BBMP wards | GeoJSON FeatureCollection | n/a |
| **OpenCity.in** | `https://opencity.in/` | Various Indian city ward maps | GeoJSON + interactive map | n/a |
| **bbmp.gov.in** (official but SSL-cert-broken in some networks) | `https://bbmp.gov.in/` | Official but intermittently unreachable | Mixed | ❌ |

**Reality check:** Pre-2023 BBMP ward datasets will be WRONG after the 2023 ward rationalization (renumbering + boundary changes). Always check the year the GeoJSON was last updated and cross-reference with ECI's 2023 delimitation notice if in doubt.

### 5. Public works / tenders

| Source | Endpoint / repo | Coverage | Format | CORS-friendly? |
|---|---|---|---|---|
| **KA e-Procurement (Kppp)** | `https://kppp.karnataka.gov.in/` (search by department / ward) | All Karnataka tenders since ~2018 | HTML (search results); some APIs at `https://kppp.karnataka.gov.in/api/...` (no docs) | ❌ Likely no CORS |
| **BBMP e-WS (works management)** | `https://bbmp.gov.in/` works tracking (if accessible) | BBMP works with status | HTML/PDF | ❌ |
| **BWSSB tenders** | `https://bwssb.gov.in/` notice section | BWSSB pipeline / UGD works | PDF (mostly scanned) | ❌ |
| **BESCOM tenders** | `https://bescom.org/tender-notices` | BESCOM electrical works | HTML/PDF | ❌ |

**Reality check:** None of these have stable APIs or CORS-friendly JSON endpoints. **For a static-site civic dashboard, the honest approach is a hand-curated sample of 20-50 entries with a "sample, not comprehensive" banner.** Real crawlers require either a server-side proxy (Cloudflare Worker) or a GitHub Actions cron that commits JSON back to the repo.

### 6. Government service portal deep-links (no data, just URLs)

The "8 Karnataka services" pattern in NammaArea is just curated hardcoded URLs — every portal is its own silo, no aggregator exists. The pattern that works:

```json
[
  {"id": "ration",      "label_en": "Ration Card (KA Food)", "url_template": "https://ahara.kar.nic.in/"},
  {"id": "voter_id",    "label_en": "Voter ID (NVSP)",      "url_template": "https://voters.eci.gov.in/"},
  {"id": "sakala",      "label_en": "Sakala Grievance",      "url_template": "https://sakala.karnataka.gov.in/"},
  ...
]
```

The user just clicks → opens official portal in new tab. No scraping, no auth, no CORS, free forever. Always include a `description` field per entry so the user knows what to expect.

**State-specific deep-link map (verified Jul 2026):**

- Karnataka: ahara.kar.nic.in, karnatakadigin.com, voters.eci.gov.in, sarathi.parivahan.gov.in, sakala.karnataka.gov.in, sevasindhuservices.karnataka.gov.in
- Karnataka utilities: bbmptax.karnataka.gov.in, bescom.in/bill-pay, water.bwssb.in, indioas.com
- India-wide: nvsp.in, sarathi.parivahan.gov.in, myaadhaar.uidai.gov.in, indane.co.in

**Gotcha — URLs rot.** Every 6-12 months, one of these portal URLs silently changes (e.g. `nvsp.in` now redirects to `voters.eci.gov.in`). Plan to spot-check URLs periodically or surface a "broken link?" report button.

## Universal scraper failure modes (India-specific)

1. **HTML changes without notice.** Karnataka portals in particular have NO versioning — a class rename breaks 100% of scrapers. Budget biweekly maintenance, not "ship once."
2. **Rate limits are silent.** Many .gov.in servers return HTTP 200 but truncate the response after N requests per IP per minute. Slow down to 1 req/s; rotate User-Agent; cache aggressively.
3. **PDFs are scanned images.** Most state-government PDFs are scanned-paper scans, not text-extractable. `pdftotext` returns empty. OCR (tesseract) is slow + inaccurate. The pragmatic answer: skip these sources or pay for human verification.
4. **Bilingual fields.** Many portals render both Kannada and English with mixed Unicode/HTML. Grepping "Constituency" misses "ವಿಧಾನಸಭಾ ಕ್ಷೇತ್ರ." Include Unicode ranges in regexes.
5. **"Last fetched X days ago" trust.** Never fake the cache timestamp. If your scraper hasn't run in 5 days, surface it prominently in the UI.

## Open-source reference projects to read

When starting a new Indian civic project, these repos are useful to skim before writing:

- **DataMeet / datameet** — community-curated Indian map data; check `datasets/` for state-specific datasets
- **Apoorv-Khatri / Political-Map** — pincode → constituency mapping (the only public bulk source)
- **opencity.in / opencity-data** — multiple-city ward boundary datasets
- **Datameet / mumbai-wards / bangalore-wards** — specific city ward geometries
- **truth-o-meter / election-results-india** — historical election results if needed

## Reference files

- `references/recipes.md` — copy-paste Python snippets for: fetching the Apoorv-Khatri dataset, scraping a Wikipedia Infobox for Incumbent + Party, calling the India Post API, verifying a pincode falls inside a ward polygon with Turf.js, parsing a KA e-Procurement result page.
- `references/state-portal-urls.md` — verified-as-of-Jul-2026 deep links for Karnataka, Tamil Nadu, Telangana, Maharashtra, Delhi, UP services + utilities.

## Related skills

- `staged-idea-to-claude-workflow` — load during the planning stage of any Indian civic side project. The "Plan-time data integrity" reference is what tells you to verify pincode / politician mappings BEFORE dispatching the build.
- `sub-agent-dispatch` — Researcher agent is the right dispatch target for ground-truthing politician names or PC/AC boundaries.