# Kite MCP Connection Reference

## Overview

Two paths to connect StockMan to Zerodha:

### Path 1: Self-Hosted (Recommended for CLI)

1. **Generate API keys**: Zerodha Console → Settings → API Keys
2. **Clone the server**:
   ```bash
   git clone https://github.com/zerodha/kite-mcp-server
   cd kite-mcp-server
   ```
3. **Configure** (.env):
   ```
   KITE_API_KEY=your_api_key
   KITE_API_SECRET=your_api_secret
   APP_MODE=http
   APP_PORT=8080
   ```
4. **Run**: `go run main.go`
5. **Configure Hermes**: Add to config.yaml:
   ```yaml
   mcp_servers:
     kite:
       url: "http://localhost:8080/mcp"
   ```

### Path 2: Hosted MCP (Current Setup)

- Endpoint: `https://mcp.kite.trade/mcp`
- Works for CLI agents via `mcp_kite_login` → user clicks browser link → session active
- **Limitation**: OAuth requires browser interaction — cannot auto-refresh

## Session Expiry & Re-Authentication

The hosted MCP session expires periodically. When `mcp_kite_get_holdings` returns a session error:

1. Call `mcp_kite_login` — returns a browser login link
2. Present the link to user (make it clickable markdown)
3. User clicks link → logs in → confirms "Done"
4. Call `mcp_kite_get_holdings` again to verify session is active
5. Proceed with the original task

**In cron jobs**: If session is expired, report "⚠️ Kite session expired — re-authentication required" with the login link. Do NOT return `[SILENT]` until user confirms re-auth.

## Tools Available

Once connected:
- `get_holdings` — Portfolio holdings
- `get_positions` — Current positions
- `get_margins` — Account margins
- `get_profile` — User profile
- `get_orders` / `get_trades` — Order history
- `get_quotes` / `get_ltp` — Real-time prices
- `search_instruments` — Find stocks by name/symbol
