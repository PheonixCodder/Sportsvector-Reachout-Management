# Tier 2 Templates — Cross-Session Memory (`memory/`) & Pipeline Specs (`specs/`)

> **Usage:** Every repository scaffolded by `outreach-system-architect` must initialize these four files in `memory/` and five specifications in `specs/`.

---

## 1. `memory/CURRENT_STATE.md` Template

Tracks the live operational state of the repository:
- **Section 1 — Executive Summary:** Target product, parent company, and current 4-Tier architecture status.
- **Section 2 — Infrastructure & MCP Connectivity Table:**
  - Columns: `Subsystem | Endpoint / Config Location | Status | Notes / Active Account IDs`
  - Rows: `Composio MCP (Repo-Scoped)`, `Apollo MCP (Repo-Scoped)`, `Google Maps Scraper (:8080)`, `OpenSERP (:7000)`, `Reacher (:8081)`, `Truemail (:8082)`, `Go Email Verifier (:8083)`, `6-Layer Python Verification Waterfall`.
- **Section 3 — Active Outreach Queues & Campaign Progress Table:**
  - Columns: `Campaign / Vertical | Region | Scraped Leads (data/raw_maps) | Enriched (data/enriched) | Verified Safe (data/verified_batches) | Enrolled in Apollo | Bounce Rate`
- **Section 4 — Prioritized Next Actions for Next Session:** Numbered action items so the next agent session knows immediately what to execute.

---

## 2. `memory/DECISIONS.md` Template

Stores immutable Architecture Decision Records (`ADR-001` through `ADR-006+`). Every ADR entry includes:
- `Date`: `YYYY-MM-DD (Session NNN)`
- `Status`: `LOCKED` (or `SUPERSEDED BY ADR-XXX`)
- `Decision`: Exact technical and operational rule.
- `Rationale`: Why this decision was made.

Required Baseline ADRs:
- **ADR-001:** Target Product vs. Parent Company Positioning
- **ADR-002:** 4-Tier Repository Architecture & Zero Root File Sprawl
- **ADR-003:** Strict Repo-Scoped MCP Isolation (Composio Key + Namespaced `apollo-<project-slug>`)
- **ADR-004:** 6-Layer Email Verification Gate (`<2%` Bounce Ceiling, Target `0%`)
- **ADR-005:** Zero-Credit Decision-Maker Enrichment & Pain-Point Personalization
- **ADR-006:** Modular Multi-Resource Registries in `registries/`

---

## 3. `memory/OUTREACH_LEDGER.md` Template

The chronological audit trail of all outreach activity:
- **Section 1 — Cumulative Outreach Metrics Summary Table:** Total Raw Scraped, Total Enriched Decision-Makers, Total Verified `safe_to_send`, Total Enrolled in Apollo, Active Bounce Rate (`<2.0%` ceiling), Inbound Replies / Booked Demos.
- **Section 2 — Batch Execution Ledger Table:** `Batch ID | Date | Vertical(s) | Region / City | Raw Scraped | Enriched w/ Email | Verified Safe | Enrolled in Apollo (Sequence ID) | Output Artifact Path`.
- **Section 3 — Deliverability & Inbox Health Audit Log:** `Audit Date | Mailbox Checked | Sent (Last 7d) | Bounces Detected | Risky Contacts Stopped | Bounce Notifications Trashed | Real Thread Count Preserved | Status`.
- **Section 4 — High-Priority Prospect Replies & Demo Bookings:** `Date | Prospect Name & Role | Company / Organization | Email | Vertical / Country | Reply Summary & Status | Next Action / Owner`.

---

## 4. `memory/sessions/YYYY-MM-DD-session-001.md` Template

Records for each session:
1. **Key Discussions & Context Established**
2. **Decisions Locked (Referenced by ADR ID in `memory/DECISIONS.md`)**
3. **Artifacts, Pipelines & Connections Created or Updated**

---

## 5. `specs/01..05-*.md` Contracts

1. **`specs/01-scraping-and-discovery.md` (`SPEC-01`):**
   - Defines target verticals (`--sport` or `--vertical`), geographic hubs (`--region`), required Google Maps fields (`Company Name`, `Category`, `Address`, `Phone`, `Website`, `Direct Scraped Emails`, `Rating`, `Review Count`, `Social Media URLs`), noise filtering rules, and output storage contract (`data/raw_maps/<region>_<vertical>_<YYYY-MM-DD>.csv`).
2. **`specs/02-email-verification-stack.md` (`SPEC-02`):**
   - Defines the `<2.0%` bounce mandate and the exact acceptance logic for Layers 1 through 6.
3. **`specs/03-enrichment-and-personalization.md` (`SPEC-03`):**
   - Defines the Decision-Maker Discovery Hierarchy (Tier 1 Economic Buyers, Tier 2 Operational Directors, Tier 3 Frontline/Coaching Leadership), discovery channels (Website crawl, OpenSERP LinkedIn X-Ray, Email local-part inference), and custom personalization templates.
4. **`specs/04-apollo-sequence-operations.md` (`SPEC-04`):**
   - Defines the 5 Pre-Enrollment Gates (6-Layer Verification Pass, Mailbox Verification, Sequence Verification, Account Creation & Domain Linking, Contact Deduplication), the 6-Step Automated Email Cadence (`50–55/day` cap), and the Twice-Weekly Deliverability & Bounce Protection Loop.
5. **`specs/05-composio-workspace-sync.md` (`SPEC-05`):**
   - Defines multi-account management across `gmail`, `googlesheets`, `googledocs`, `googlecalendar`, and `calendly` via `pipelines/composio_sync/workspace_manager.py`.
