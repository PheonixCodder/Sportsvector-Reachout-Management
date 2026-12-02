# Spec 05 — Composio MCP Multi-Workspace Synchronization (Gmail, Sheets, Docs, Calendar, Calendly)

> **Spec ID:** `SPEC-05`
> **Implementation Script:** `pipelines/composio_sync/workspace_manager.py`
> **MCP Endpoint:** `https://connect.composio.dev/mcp` (Repo-Scoped Key: `${VECTOR_ACADEMY_COMPOSIO_KEY}`)
> **Registries:** [`registries/mailboxes.md`](../registries/mailboxes.md), [`registries/sheets-and-docs.md`](../registries/sheets-and-docs.md), [`registries/calendly-and-links.md`](../registries/calendly-and-links.md)

---

## 1. Multi-Account Architecture in Composio

Composio MCP supports connecting **multiple accounts per toolkit** using distinct account IDs and human-readable aliases (e.g., `alias: "outreach_mailbox_1"`, `alias: "founder_mailbox"`).

### Supported Toolkits & Their Role in Vector Academy Outreach
1. **`gmail` (Multiple Mailboxes):**
   - Check inbound replies across all sender mailboxes registered in [`registries/mailboxes.md`](../registries/mailboxes.md).
   - Detect bounce notifications (`from:mailer-daemon OR from:postmaster OR "Delivery Status Notification"`) and clean them to Trash after pausing the contact in Apollo.
   - Draft or send personalized follow-up replies to interested academy owners and directors.
2. **`googlesheets` (Multiple Lead & Tracking Spreadsheets):**
   - Sync scraped, enriched, and 6-layer verified sports academy datasets to the Google Sheets tabs listed in [`registries/sheets-and-docs.md`](../registries/sheets-and-docs.md).
   - Maintain live status columns (`Verification Status`, `Verification Mode`, `Gateway`, `Safe To Send`, `Apollo Sequence Status`, `Last Contacted`).
3. **`googledocs` (Multiple Playbooks, Copybooks & Contracts):**
   - Read and update master email sequence copybooks, academy demo scripts, Subsidy Program agreements, and partnership contracts listed in [`registries/sheets-and-docs.md`](../registries/sheets-and-docs.md).
4. **`calendly` & `googlecalendar` (Multiple Booking Links & Rep Calendars):**
   - Pull scheduled Vector Academy demo events from Calendly & Google Calendar.
   - Cross-reference attendee emails against active Apollo sequences so prospects who book a demo are immediately marked as `Replied / Demo Booked` in [`memory/OUTREACH_LEDGER.md`](../memory/OUTREACH_LEDGER.md) and removed from automated follow-up steps.

---

## 2. Standard Synchronization Workflow

1. **Verify Active Connections:**
   ```powershell
   python pipelines/composio_sync/workspace_manager.py --status
   ```
2. **Add or Re-Authenticate a Toolkit Connection:**
   ```powershell
   python pipelines/composio_sync/workspace_manager.py --connect gmail googlesheets googledocs googlecalendar calendly
   ```
   - Present the returned `redirect_url` markdown links to the user.
   - Once the user completes OAuth, run `--status` again and record the `account_id` and `alias` in the corresponding file under `registries/`.
3. **Batch Sheet Updates (`GOOGLESHEETS_VALUES_UPDATE`):**
   - Always read the target Spreadsheet ID and Tab Name from [`registries/sheets-and-docs.md`](../registries/sheets-and-docs.md) before pushing updates.
   - After updating any sheet tab, log the row range and timestamp in [`memory/OUTREACH_LEDGER.md`](../memory/OUTREACH_LEDGER.md).
