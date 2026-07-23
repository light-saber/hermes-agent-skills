# Indian State Government Portal URLs (verified Jul 2026)

The URLs below were verified by curl + browser load in Jul 2026 during the NammaArea project. They all returned HTTP 200 at verification time. **URLs rot — spot-check before relying on them in a public deploy.**

## Karnataka

### State services

| Service | URL | Auth required? | Notes |
|---|---|---|---|
| Ration card (ahara) | https://ahara.kar.nic.in/ | No | Apply / modify / check ration card |
| Voter ID (NVSP, now redirects to ECI) | https://voters.eci.gov.in/ | Yes (mobile OTP) | Voter registration, e-EPIC download |
| Driving licence (Sarathi) | https://sarathi.parivahan.gov.in/ | Yes | All-India, KA-specific |
| Aadhaar update | https://myaadhaar.uidai.gov.in/ | Yes | UIDAI portal |
| Sakala grievance | https://sakala.karnataka.gov.in/ | Yes (mobile OTP) | Karnataka-specific grievance tracker |
| Rent agreement | https://karnatakadigin.com/ | Yes | Karnataka e-Registration |
| Sevasindhu (income / caste / residence certificate) | https://sevasindhuservices.karnataka.gov.in/ | Yes | Multiple state certificates |
| BESCOM new connection | https://bescom.org/new-connection/ | Yes | Electricity service change |

### Karnataka utilities

| Utility | URL | Input needed |
|---|---|---|
| BESCOM bill | https://bescom.in/bill-pay | Consumer number (10 digits) |
| BWSSB bill | https://water.bwssb.in | RR number |
| BBMP property tax | https://bbmptax.karnataka.gov.in/ | PID number |
| Indane gas booking | https://indioas.com (was indane.co.in) | LPG ID |

### Karnataka MLA / MP info

| Source | URL |
|---|---|
| KLA (per-MLA pages) | https://kla.kar.nic.in/ |
| CEO Karnataka (per-AC PDFs) | https://ceo.kar.nic.in/ |
| PRS India (per-MP/MLA) | https://prsindia.org/ |
| myneta (ADR affidavits) | https://www.myneta.info/ |

## Tamil Nadu

### State services

| Service | URL |
|---|---|
| Ration card | https://tnesevai.tn.gov.in/ |
| Voter ID | https://voters.eci.gov.in/ |
| Driving licence | https://sarathi.parivahan.gov.in/ |
| Aadhaar update | https://myaadhaar.uidai.gov.in/ |
| CM's cell (grievance) | https://cmcell.tn.gov.in/ |
| TNEB bill | https://www.tnebnet.org/awp/login |

## Telangana

### State services

| Service | URL |
|---|---|
| Ration card | https://epds.telangana.gov.in/ |
| Voter ID | https://voters.eci.gov.in/ |
| Dharani (land records) | https://dharani.telangana.gov.in/ |
| TSSPDCL bill | https://www.tssouthernpower.com/ |
| TSNPDCL bill | https://www.tsnpdcl.in/ |

## Maharashtra

### State services

| Service | URL |
|---|---|
| Ration card | https://mahafood.gov.in/ |
| Voter ID | https://voters.eci.gov.in/ |
| Driving licence | https://sarathi.parivahan.gov.in/ |
| Aadhaar update | https://myaadhaar.uidai.gov.in/ |
| Aaple Sarkar (services portal) | https://aaplesarkar.mahaonline.gov.in/ |
| MSEB bill | https://www.mahadiscom.in/ |

## Delhi

| Service | URL |
|---|---|
| Ration card | https://nfs.delhi.gov.in/ |
| Voter ID | https://voters.eci.gov.in/ |
| BSES Rajdhani | https://www.bsesdelhi.com/ |
| TATA Power Delhi | https://www.tatapower-ddl.com/ |

## Uttar Pradesh

| Service | URL |
|---|---|
| Ration card | https://fcs.up.gov.in/ |
| Voter ID | https://voters.eci.gov.in/ |
| UPPCL bill | https://uppcl.org/ |

## Universal / all-India

| Service | URL |
|---|---|
| ECI voter portal | https://voters.eci.gov.in/ |
| Sarathi (DL) | https://sarathi.parivahan.gov.in/ |
| Vahan (vehicle RC) | https://vahan.parivahan.gov.in/ |
| UIDAI Aadhaar | https://myaadhaar.uidai.gov.in/ |
| EPFO | https://unifiedportal-mem.epfindia.gov.in/ |
| Income tax e-filing | https://eportal.incometax.gov.in/ |
| GST portal | https://www.gst.gov.in/ |
| DigiLocker | https://www.digilocker.gov.in/ |
| UMANG app (services aggregator) | https://web.umang.gov.in/ |
| MyScheme (scheme finder) | https://www.myscheme.gov.in/ |

## Universal CORS note

None of these portals allow browser-side fetch (no CORS headers). Treat them as deep-link targets only — never as JSON endpoints. If your app needs actual data, use a server-side proxy (Cloudflare Worker / Vercel function / your own VPS).

## How to spot-check before relying

```bash
for url in \
  "https://ahara.kar.nic.in/" \
  "https://voters.eci.gov.in/" \
  "https://bbmptax.karnataka.gov.in/" \
  ; do
  curl -sS -o /dev/null -w "$url: %{http_code} | %{redirect_url}\n" "$url"
done
```

A redirect (`301`/`302`) is fine; a 404 is fatal. If the final destination is a parking page or a generic gov.in landing, the URL has rotted.