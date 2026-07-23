# Stock Screener Reference — NSE + US via yfinance

## yfinance Ticker Symbol Conventions

| Market | Format | Example |
|--------|--------|---------|
| NSE (India) | `.NS` suffix | `ICICIBANK.NS`, `TCS.NS`, `NATIONALUM.NS` |
| BSE (India) | `.BO` suffix | `SBIN.BO` |
| US (NYSE/NASDAQ) | plain ticker | `AAPL`, `MSFT`, `NVDA` |
| ETFs (India) | `.NS` suffix | `GOLDBEES.NS`, `SILVERBEES.NS` |

**CRITICAL**: Even if a ticker is in `BANKS_NBFC` (interest coverage exempt list), it STILL needs `.NS` for Indian stocks. The bank exemption applies **only to filter logic**, not to ticker symbol format.

```python
def to_yf_symbol(ticker: str) -> str:
    if ticker.endswith('.NS') or ticker.endswith('.BO'):
        return ticker
    if ticker in US_WATCHLIST:
        return ticker  # US: no suffix needed
    return f"{ticker}.NS"  # Indian: always add .NS

# Correct:
# ICICIBANK -> ICICIBANK.NS ✅
# AAPL -> AAPL ✅
# JPM -> JPM ✅ (US bank, no suffix)

# WRONG (original bug):
# ICICIBANK -> ICICIBANK ❌ (yfinance 404)
```

## Gross Margin Extraction — Prefer `Gross Profit` Row

US companies (MSFT, AAPL, AMZN, META, etc.) have a `Gross Profit` row in their income statement. Indian companies typically do not — they have `Cost of Revenue` instead.

**The bug**: Code doing `(rev - cogs) / rev` where `cogs` was missing → pandas broadcasts `rev - [array]` → result near 100%.

**The fix**:
```python
# Prefer Gross Profit / Revenue (works for both US and Indian companies)
gp = get_val(financials, 'Gross Profit', col_idx=i)
if gp and rev and rev > 0:
    gross_margins.append(gp / rev * 100)
else:
    # Fall back to Revenue - COGS
    cogs = get_val(financials, 'Cost of Revenue', col_idx=i)
    if cogs and cogs != 0:
        gross_margins.append((rev - cogs) / rev * 100)
    else:
        gross_margins.append(None)
```

## Bank/NBFC Filter Exemptions

The 7-filter quality gate has multiple exemptions by design:

| Filter | Indian Banks | US Banks | ETFs |
|--------|-------------|----------|------|
| Interest Coverage | ✅ Exempt | ✅ Exempt | N/A |
| Gross Margin | ✅ Exempt | ✅ Exempt | ❌ NOT exempt |
| All other filters | ❌ NOT exempt | ❌ NOT exempt | ❌ NOT exempt |

**Why gross margin exemption?** Banks don't have Cost of Revenue or Gross Profit — they show `GM = 0.0%` or `None` via yfinance, which causes them to spuriously fail the `GM > 15%` filter every time. Since banks are already exempt from interest coverage (same logic), gross margin exemption follows naturally. Without this, every bank in the watchlist incorrectly fails quality gate #4.

**IMPORTANT — ticker suffix vs filter exemption**: `BANKS_NBFC` membership determines filter exemptions only. It does NOT determine ticker suffix format. Indian banks (ICICIBANK, KOTAKBANK, etc.) STILL need `.NS` suffix in yfinance calls — bank membership is irrelevant to symbol format. The original bug had `to_yf_symbol()` returning `ICICIBANK` without `.NS` because it was in `BANKS_NBFC`, causing yfinance 404 errors.

## Current Screener Repos

| Option | Repo | Branch | Description |
|--------|------|--------|-------------|
| A | `stock-screener-option-a/` | `option-a-enhanced-screener` | Enhanced screener: auto-data + 7-filter + F-Score + cron |
| B | `stock-screener-option-b/` | `option-b-full-pipeline` | Full 3-stage funnel: quality screen → F-Score ranking → 4-master notes |

Both are clones of `/root/.hermes/scripts/stock-screener/` (original — do not modify).

## Live Webpage — Option B Stock-Card Attribute Structure

When editing `/var/www/stock-screener/index.html` (stock screener comparison page at `http://145.223.23.96:8081`):

- Option B stock-cards do **not** always have `data-exchange` or `data-signal` attributes — bare `<div class="stock-card">` silently fail JS filtering
- Fix: find `<div class="stock-card">` immediately followed by `\n    <div class="stock-header">` and replace with `<div class="stock-card" data-exchange="{NSE|US}" data-signal="{signal}">`
- Verify: `grep -c 'data-exchange=' /var/www/stock-screener/index.html` → should be 44+ after all cards are tagged

## yfinance Data for Indian Stocks — Known Quirks

- Indian fiscal year (April–March): TCS, INFY, etc. report Mar FY. yfinance returns fiscal years directly.
- ETFs (GOLDBEES, SILVERBEES): Available as `.NS` but financial data is limited — check `fundamentals.json` for `None` values.
- `gross_profit` row: Rare for Indian companies via yfinance; use `Cost of Revenue` fallback.
- `shares` (share count): Use `balance_sheet.loc['Share Issued']` — may need `Stockholders Equity` fallback.

## AI Berkshire Framework Reference

See `github.com/xbtlin/ai-berkshire` — 4-master methodology (Buffett/Munger/Duan Yongping/Li Lu):
- `/quality-screen` — 7-filter quality gate (this session's source)
- `/industry-funnel` — 3-stage funnel: 30-60 candidates → ≤10 → 3 deep analysis
- `/investment-checklist` — 6-gate Buffett checklist with 8 quick-kill rules
