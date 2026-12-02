# Tier 3 Templates — Repo-Scoped MCP Isolation & Multi-Resource Registries (`registries/`)

> **CRITICAL ISOLATION RULE:** Always namespace the Apollo MCP server as `"apollo-<project-slug>"` in both `.mcp.json` and `.agents/plugins/<project-slug>-mcp/mcp_config.json`. Never name it `"apollo"` or it will collide with other projects' cached OAuth tokens.

---

## 1. Repo-Scoped MCP Configuration Files

### `.mcp.json` (Repository Root) & `.agents/plugins/<project-slug>-mcp/mcp_config.json`
```json
{
  "mcpServers": {
    "composio": {
      "url": "https://connect.composio.dev/mcp",
      "serverUrl": "https://connect.composio.dev/mcp",
      "headers": {
        "x-consumer-api-key": "<REPO_SCOPED_COMPOSIO_KEY>"
      }
    },
    "apollo-<project-slug>": {
      "url": "https://mcp.apollo.io/mcp",
      "serverUrl": "https://mcp.apollo.io/mcp"
    }
  }
}
```

### `.agents/plugins/<project-slug>-mcp/plugin.json`
```json
{
  "name": "<project-slug>-mcp",
  "author": "<Company / Product Name>",
  "homepage": "<Product Website URL>"
}
```

### `.agents/plugins.json` & `.agents/skills.json`
- `.agents/plugins.json`: `{"entries": [{"path": ".agents/plugins"}]}`
- `.agents/skills.json`: `{"entries": [{"path": ".agents/skills"}]}`

---

## 2. Multi-Resource Registry Schemas (`registries/`)

### A. `registries/mailboxes.md`
Tracks every connected outreach mailbox across Apollo MCP and Composio Gmail MCP:
- **Columns:** `Mailbox Alias | Email Address | Owner / Sender Name | Apollo email_account_id / user_id | Composio Gmail account_id | Daily Send Cap | Bounce Rate (Target <2%) | Assigned Sequences / Verticals | Status`
- **Verification Commands:**
  - Apollo MCP: Call `apollo_email_accounts_index` or `apollo_users_search` on `ServerName: "<project-slug>-mcp_apollo-<project-slug>"`.
  - Composio MCP: Run `python pipelines/composio_sync/workspace_manager.py --status` and verify email identity via `GMAIL_GET_PROFILE`.

### B. `registries/sheets-and-docs.md`
Tracks all Google Spreadsheets (`spreadsheet_id`, `Tab Name`, `gid`, row counts) and Google Docs / Word Docs (`document_id`, purpose), plus enforces the **Standard 16-Column Master Google Sheet Schema (`A:P`)**:
- `A`: `Name` (Verified Decision-Maker Full Name)
- `B`: `Title` (Decision-Maker Role)
- `C`: `Company Name` (Clean Business / Academy Name)
- `D`: `Email` (Verified Corporate / Leadership Email)
- `E`: `Verification Status` (`deliverable (94)`, etc.)
- `F`: `Safe To Send` (`TRUE` or `FALSE` — Hard gate for Apollo enrollment)
- `G`: `Mail Gateway` (`m365`, `google_workspace`, `mimecast`, `proofpoint`, `barracuda`, `custom_smtp`)
- `H`: `Sport Vertical` / `Business Vertical`
- `I`: `Program Highlights` / `Venue Highlights`
- `J`: `Custom Pain Opener` (Tailored 1–2 sentence opener)
- `K`: `Website`
- `L`: `Phone`
- `M`: `Person Linkedin Url`
- `N`: `City & Country`
- `O`: `Rating & Reviews`
- `P`: `Apollo Status` (`Queued`, `Enrolled:<seq_id>`, `Replied`, `Booked Demo`, `Stopped`)

### C. `registries/calendly-and-links.md`
Tracks:
1. **Official Product & Parent Company URLs:** Main platform URL, conversion offer URL (e.g., Subsidy Program / Free Audit / Product Tour), parent company URL, and sibling product URLs.
2. **Registered Calendly Booking Links:** `Calendly Alias | Event Type / Rep | Booking URL | Composio Calendly account_id | Target Audience / Region | Status`.

### D. `registries/apollo-sequences.md`
Tracks:
1. **Registered Apollo Sequences:** `Sequence Alias | Sequence Name in Apollo | Apollo sequence_id | Target Vertical / Region | Assigned Mailbox | Steps | Daily Cap | Active Contacts | Status`.
2. **Custom Contact Fields & Merge Variables Used in Sequences.**
