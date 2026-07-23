# Indian Civic Data — Copy-Paste Recipes

Python + curl snippets for the data sources in the umbrella skill. All were run on a Linux host with `python3.11`, `pandas`, `pyreadstat`, `requests`, `urllib`. Substitute paths as needed.

## 1. Fetch the Apoorv-Khatri pincode-to-constituency dataset

```bash
curl -sS -L "https://raw.githubusercontent.com/Apoorv-Khatri/Political-Map/main/Political%20Map/pincode_political_map.dta" -o /tmp/pin_pol.dta
```

```python
import pandas as pd
df = pd.read_stata('/tmp/pin_pol.dta')
df['pincode'] = df['pincode'].astype(int).astype(str).str.zfill(6)

# Bangalore district only
bangalore = df[df['district_name'].isin(['Bangalore', 'Bangalore Rural'])].copy()

# All Bangalore pincodes by Parliament
print(bangalore.groupby('parliament_name').size())
# BANGALORE CENTRAL     31
# BANGALORE NORTH       35
# BANGALORE RURAL       20
# BANGALORE SOUTH       20
# CHIKKBALLAPUR         23
```

**Output schema:** each row → one pincode → `{parliament_name, parliament_code, assembly_name, assembly_code, district_name, state_name}`.

## 2. India Post pincode API

```python
import urllib.request, json

def post_offices(pincode):
    url = f"https://api.postalpincode.in/pincode/{pincode}"
    req = urllib.request.Request(url, headers={'User-Agent': 'myapp/1.0'})
    with urllib.request.urlopen(req, timeout=10) as r:
        data = json.load(r)
    # Returns array; first element has 'PostOffice' list
    if data[0]['Status'] == 'Success':
        return [
            {
                'name': p['Name'],
                'district': p['District'],
                'division': p['Division'],
                'state': p['State'],
                'delivery': p['DeliveryStatus'],
            }
            for p in data[0]['PostOffice']
        ]
    return []

# Example
print(post_offices('560061'))
# [
#   {'name': 'Chikkalasandra',  'district': 'Bangalore', 'division': 'Bangalore South', 'state': 'Karnataka', 'delivery': 'Non-Delivery'},
#   {'name': 'Subramanyapura',  'district': 'Bangalore', 'division': 'Bangalore South', 'state': 'Karnataka', 'delivery': 'Delivery'}
# ]
```

**CORS:** returns permissive headers — can be called from browser JS without a proxy. Rate limit: undocumented, but ~1 req/s is safe.

## 3. Wikipedia Infobox scraping for Karnataka MLAs

```python
import urllib.request, urllib.parse, re, json, time

def wiki_mla(ac_name):
    """Try multiple URL patterns for Karnataka Assembly constituency pages."""
    safe = ac_name.replace(' ', '_').replace('.', '.').replace('(', '').replace(')', '')
    base = "https://en.wikipedia.org/wiki/"
    candidates = [
        f"{safe}_Assembly_constituency",
        f"{safe},_Karnataka_Assembly_constituency",
        f"{safe}_(Vidhana_Sabha_constituency)",
        f"{safe}_(state_assembly_constituency)",
    ]
    for path in candidates:
        try:
            url = base + path
            req = urllib.request.Request(url, headers={'User-Agent': 'myapp/1.0 (you@example.com)'})
            with urllib.request.urlopen(req, timeout=8) as r:
                html = r.read().decode('utf-8', errors='ignore')

            # Pattern: Incumbent in infobox
            m_inc = re.search(r'Incumbent</b>[^<]*<div[^>]*>\s*<b><a[^>]*>([^<]+)</a>', html)
            m_party = re.search(r'<th[^>]*scope="row"[^>]*>Party</th>\s*<td[^>]*><a[^>]*>([^<]+)</a>', html)

            if m_inc:
                return {
                    'mla_name': m_inc.group(1).strip(),
                    'mla_party': m_party.group(1).strip() if m_party else 'Unknown',
                }
        except Exception:
            pass
        time.sleep(0.5)
    return None
```

**Reality check:** URL patterns vary enough that you need 4-6 candidates per AC. Wikipedia has helper redirect pages sometimes — check `https://en.wikipedia.org/wiki/Special:Search?search=Chikkasandra+assembly+constituency` if all patterns fail.

**Gotcha:** Some Wikipedia pages have `Incumbent` inside a `<div>` wrapper; the regex above handles both layouts but you'll occasionally need to extend.

## 4. Wikipedia Infobox scraping for Karnataka MPs

```python
def wiki_mp(pc_name):
    """Lok Sabha constituency page → MP + party."""
    safe = pc_name.replace(' ', '_')
    url = f"https://en.wikipedia.org/wiki/{safe}_Lok_Sabha_constituency"
    req = urllib.request.Request(url, headers={'User-Agent': 'myapp/1.0 (you@example.com)'})
    with urllib.request.urlopen(req, timeout=10) as r:
        html = r.read().decode('utf-8', errors='ignore')

    # Look for the MP name in the infobox "Incumbent" row
    m_inc = re.search(r'Incumbent</b>[^<]*<div[^>]*>\s*<b><a[^>]*>([^<]+)</a>', html)
    m_party = re.search(r'<th[^>]*scope="row"[^>]*>Party</th>\s*<td[^>]*><a[^>]*>([^<]+)</a>', html)
    if m_inc:
        return {'mp_name': m_inc.group(1).strip(), 'mp_party': m_party.group(1).strip() if m_party else 'Unknown'}
    return None
```

## 5. Forward-geocode Indian pincodes via Nominatim

```python
import urllib.request, urllib.parse, time, json

def nominatim_geocode(pincode):
    """Returns (lat, lng) for an Indian pincode via Nominatim. Rate-limited 1 req/s."""
    q = f"{pincode}, Karnataka, India"  # adjust state as needed
    url = f"https://nominatim.openstreetmap.org/search?{urllib.parse.urlencode({'q': q, 'format': 'json', 'limit': 1})}"
    req = urllib.request.Request(url, headers={"User-Agent": "myapp-personal/1.0 (you@example.com)"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            arr = json.load(r)
        if arr:
            return (round(float(arr[0]['lat']), 6), round(float(arr[0]['lon']), 6))
    except Exception:
        pass
    return (None, None)

# Batch with rate-limit
result = {}
for pc in pincodes:
    result[pc] = nominatim_geocode(pc)
    time.sleep(1.05)  # Nominatim usage policy: max 1 req/s
```

**Gotcha:** A few pincodes (industrial, post-office-only) don't resolve. Store `None, None` and degrade gracefully in the UI (Bangalore-center approximation).

**Gotcha:** Always include a real `User-Agent` (with contact email) — Nominatim will block generic UAs after a few requests.

## 6. Point-in-polygon: pincode coords → ward

Assuming you have `data/wards.geojson` (FeatureCollection of polygons with `properties.ward_no`):

**Browser-side (uses Turf.js global):**

```javascript
const pt = turf.point([lng, lat]);  // turf uses [lng, lat]!
for (const feat of state.wards_data.features) {
  if (turf.booleanPointInPolygon(pt, feat)) {
    state.ward_no = feat.properties.ward_no;
    state.ward_name = feat.properties.ward_name;
    break;
  }
}
```

**Server-side (Python with shapely — much faster for many polygons):**

```python
from shapely.geometry import Point, shape

with open('data/wards.geojson') as f:
    g = json.load(f)

# Build a spatial index — shapely STRtree
from shapely.strtree import STRtree
geoms = []
ward_by_id = {}
for i, feat in enumerate(g['features']):
    geom = shape(feat['geometry'])
    geoms.append(geom)
    ward_by_id[id(geom)] = feat['properties']
tree = STRtree(geoms)

def find_ward(lat, lng):
    pt = Point(lng, lat)  # (lng, lat) order
    candidates = tree.query(pt)
    for geom in candidates:
        if geom.contains(pt):
            return ward_by_id[id(geom)]
    return None
```

For Bangalore's 198 wards, the in-brower Turf.js approach is fast enough (~10ms). For pan-India datasets (10k+ wards), use the Python shapely version.

## 7. data.gov.in: PIN code dataset

```bash
curl -sS --globoff \
  "https://api.data.gov.in/resource/71818d1a-c114-46cb-aa9b-56ed70d4bc4a?api-key=<YOUR_KEY>&format=csv&offset=0&limit=2000&filters%5Bstatename%5D=KARNATAKA&filters%5Bdistrictname%5D=BANGALORE" \
  | head -10
```

```csv
stateCode,stateNameEnglish,localBodyCode,localBodyNameEnglish,localBodyTypeName,pincode
29,Karnataka,276600,Bbmp,"Municipal Corporations",560111
29,Karnataka,276600,Bbmp,"Municipal Corporations",560110
29,Karnataka,276600,Bbmp,"Municipal Corporations",560095
29,Karnataka,276600,Bbmp,"Municipal Corporations",560061
29,Karnataka,276600,Bbmp,"Municipal Corporations",560035
...
```

**Get a free API key:** register at https://data.gov.in/ → My Account → API Key.

**Gotcha:** `filters[statename]` URL syntax is shell-quote-unfriendly. Either URL-encode the brackets (`%5B%5D`) or use `--globoff` with curl, or `urllib.parse.urlencode` from Python.

**Gotcha:** The dataset caps at 2000 rows per call. For full coverage, paginate with `offset=2000, 4000, ...` or filter more aggressively.

**Field limitation:** This dataset has NO PC/AC columns. It tells you which pincodes exist in which district / local body. For PC/AC, you still need the Apoorv-Khatri dataset (recipe #1).

## 8. Curl-friendly Authorization header for private APIs

```bash
GH_TOKEN=$(gh auth token)
curl -sS -H "Authorization: token $GH_TOKEN" \
  https://api.github.com/repos/<owner>/<repo>/pages/builds/latest \
  | python3 -c "import json,sys; print(json.load(sys.stdin).get('status'))"
```

## 9. Realistic Bengaluru BBMP ward coverage check

```python
import json
g = json.load(open('data/wards.geojson'))
print(f'Total wards: {len(g["features"])}')
print(f'Ward no range: {min(int(f["properties"]["ward_no"]) for f in g["features"])}-{max(int(f["properties"]["ward_no"]) for f in g["features"])}')
# Verify post-2023 delimitation: 198 wards, 1-198 range, no gaps
```

A valid post-2023 BBMP GeoJSON should have ~198 features with ward_no 1-198 (or close to it, since BBMP has had ±5 ward renumbering in rationalization).

## 10. Verified URL table for all 32 KA Vidhana Sabha ACs + 5 PCs

The Recipes #3 + #4 fallback URL-construction patterns DON'T reliably work for every AC. Spaces in `C.V. Raman Nagar`, dots in `K.R.Pura`, multi-word names like `Gandhi Nagar` — each fails on at least one URL candidate pattern. Round 6 of NammaArea shipped wrong MLA names because of silent regex-loop failures that fell through to a memory-based hard_fixes dict.

The right pattern is a **hardcoded verified-URL table** for every AC + PC. Build once, refetch once, audit once. Drop the regex-loop fallback entirely.

```python
KA_LS_URLS = {
    'Bangalore Central':  'Bangalore_Central_Lok_Sabha_constituency',
    'Bangalore South':    'Bangalore_South_Lok_Sabha_constituency',
    'Bangalore North':    'Bangalore_North_Lok_Sabha_constituency',
    'Bangalore Rural':    'Bangalore_Rural_Lok_Sabha_constituency',
    'Chikkaballapur':     'Chikballapur_Lok_Sabha_constituency',  # note spelling diff
}

KA_AC_URLS = {
    'Yelahanka':           'Yelahanka_Assembly_constituency',
    'K.R.Pura':            'K._R._Pura_Assembly_constituency',
    'Byatarayanapura':     'Byatarayanapura_Assembly_constituency',
    'Yeshvanthapura':      'Yeshvanthapura_Assembly_constituency',
    'Rajarajeshwarinagar': 'Rajarajeshwarinagar_Assembly_constituency',
    'Dasarahalli':         'Dasarahalli_Assembly_constituency',
    'Mahalakshmi Layout':  'Mahalakshmi_Layout_Assembly_constituency',
    'Malleshwaram':        'Malleshwaram_Assembly_constituency',
    'Hebbal':              'Hebbal_Assembly_constituency',
    'Pulakeshinagar':      'Pulakeshinagar_Assembly_constituency',
    'Sarvagnanagar':       'Sarvagnanagar_Assembly_constituency',
    'C.V. Raman Nagar':    'C._V._Raman_Nagar_Assembly_constituency',
    'Shivajinagar':        'Shivajinagar,_Karnataka_Assembly_constituency',
    'Shanti Nagar':        'Shanti_Nagar_Assembly_constituency',
    'Gandhi Nagar':        'Gandhi_Nagar,_Karnataka_Assembly_constituency',
    'Rajaji Nagar':        'Rajaji_Nagar_Assembly_constituency',
    'Govindraj Nagar':     'Govindraj_Nagar_Assembly_constituency',
    'Vijay Nagar':         'Vijay_Nagar_Assembly_constituency',
    'Chamrajpet':          'Chamrajpet_Assembly_constituency',
    'Chickpet':            'Chickpet_Assembly_constituency',
    'Basavanagudi':        'Basavanagudi_Assembly_constituency',
    'Padmanaba Nagar':     'Padmanaba_Nagar_Assembly_constituency',
    'B.T.M Layout':        'B.T.M_Layout_Assembly_constituency',
    'Jayanagar':           'Jayanagar_Assembly_constituency',
    'Mahadevapura':        'Mahadevapura_Assembly_constituency',
    'Bommanahalli':        'Bommanahalli_Assembly_constituency',
    'Bangalore South':     'Bangalore_South_Assembly_constituency',
    'Anekal':              'Anekal_(Vidhana_Sabha_constituency)',
    'Hosakote':            'Hosakote_Assembly_constituency',
    'Devanahalli':         'Devanahalli_Assembly_constituency',
    'Doddaballapur':       'Doddaballapur_Assembly_constituency',
    'Nelamangala':         'Nelamangala_Assembly_constituency',
}
```

For non-Karnataka constituencies, follow the same pattern: build the table for whatever state at the start of the project, then re-use forever. Replace any entry that 404s with the working URL when discovered. Don't regenerate URLs from name patterns — they break silently.

## 11. Audit-pass: re-fetch and diff, then commit only changes

This is the pattern that fixed the wrong-MLA-name bug in NammaArea. Same URLs and extract logic as the initial write — but run as a **separate pass** that diffs against what was shipped, and commit only the diffs. The point of separating the passes is to catch "the first pass silently failed and I trusted the success flag."

```python
INCUMBENT_RE = re.compile(
    r'Incumbent</b>\s*<div[^>]*>\s*<b>\s*<a[^>]*title="[^"]+"[^>]*>([^<]+)</a>'
)
PARTY_RE = re.compile(
    r'<th[^>]*scope="row"[^>]*>Party</th>\s*<td[^>]*><a[^>]*title="([^"]+)"'
)

def fetch_incumbent(url):
    """Return (name, party) or (None, None)."""
    try:
        req = urllib.request.Request(f"https://en.wikipedia.org/wiki/{url}",
                                     headers={'User-Agent': 'audit/1.0 (sachin)'})
        with urllib.request.urlopen(req, timeout=10) as r:
            html = r.read().decode('utf-8', errors='ignore')
        if 'noarticletext' in html: return (None, None)
        m = INCUMBENT_RE.search(html)
        p = PARTY_RE.search(html)
        return (m.group(1).strip(), p.group(1).strip()) if m and p else (None, None)
    except Exception:
        return (None, None)

# Diff + apply
changes = []
for entry in shipped:
    name, party = fetch_incumbent(KA_AC_URLS[entry['ac_name']])
    if not name:
        continue
    if (name, party) != (entry['ac_name_name'], entry['ac_name_party']):
        changes.append((entry['ac_name'], entry['mla_name'], name, entry['mla_party'], party))
        entry['mla_name'], entry['mla_party'] = name, party

# Sanity check: if changes is too big (>10% of entries), something's broken — abort
if len(changes) > len(shipped) * 0.10:
    raise RuntimeError(f"Audit changed {len(changes)}/{len(shipped)} — too many, investigate")

with open('/root/nammaarea/data/mlas.json', 'w') as f:
    json.dump(shipped, f, indent=2, ensure_ascii=False)
```

**The rule:** for any politician-name dataset (MPs / MLAs / MLCs / corporators / councillors), **never ship without an audit pass.** The write pass and the audit pass are separate steps. If your audit changes >10% of entries, that's a signal the write pass was systematically wrong (likely a regex or URL pattern) — investigate before re-running.

## 12. PRS India is JS-gated — honest empty state is the right answer

PRS India (`https://prsindia.org/`) has the cleanest MP / MLA attendance + MPLADS / LAD funding data for Indian representatives. But the site is rendered with JavaScript; `curl` returns the page shell with empty data cells. Don't fake the values from memory or scrape JS-rendered pages — show a real honest empty state in the UI:

```html
<span class="stat-empty">
  attendance · <a href="https://prsindia.org/mptrack/lok-sabha" target="_blank">see PRS</a>
</span>
<span class="stat-empty">
  MPLADS · <a href="https://prsindia.org/mptrack/lok-sabha" target="_blank">see PRS</a>
</span>
```

```css
.stat-empty {
  background: transparent; color: var(--muted); font-size: 0.85em;
  padding: 0.25rem 0.6rem; white-space: nowrap;
  border: 1px dashed var(--border); border-radius: 999px;
}
.stat-empty a {
  color: var(--accent); text-decoration: underline;
  text-underline-offset: 2px; margin-left: 0.25rem;
}
```

For "I need real numbers," the workarounds are:
- (a) **Hand-curl the per-MP page** (`https://prsindia.org/mptrack/<mp-slug>`) — same JS issue, but the URL pattern is stable and you can link to it from the empty state.
- (b) **Pull from ADR / myneta.info** for attendance specifically (some MPs have question-count data there).
- (c) **Use the Lok Sabha / KLA official attendance PDFs** — published quarterly, downloadable, but requires manual download per session.

For a personal civic dashboard, option (a) — show the honest empty state with a direct link — is the right answer. PRS is the canonical source; the user should know where to find numbers, not get fake ones.

## 13. BBMP Council dissolved since 2015 — render honestly

The BBMP (Bruhat Bengaluru Mahanagara Palike) council was dissolved in 2015. **There are no current elected BBMP corporators.** Verify against the current Wikipedia article on BBMP before assuming the council is or isn't active, but as of mid-2026 the situation is:

- Last elected council: 2015
- Status: dissolved, IAS officer administration
- Subsequent elections: postponed multiple times, none held as of this writing

The right UI treatment: render `(Council suspended)` in italics with explanatory text, not invented names. Don't ship `"Sample Corporator 184"` for a civic tool that will be the user's reference for their own ward.

```json
{
  "ward_no": "184",
  "ward_name": "Uttarahalli",
  "corporator_name": "(Council suspended)",
  "corporator_party": "",
  "corporator_mobile": "",
  "ward_office_address": "Ward 184 Office, Uttarahalli"
}
```

```html
<article class="card rep">
  <span class="name">(Council suspended)</span>
  <span class="meta">BBMP council dissolved in 2015. No elected corporator since.</span>
</article>
```

When the council is reconstituted (post-2026, possibly 2027), backfill `corporator_name` from the official BBMP council 2025 PDF or CEO Karnataka's elected-representatives page. Don't preempt.