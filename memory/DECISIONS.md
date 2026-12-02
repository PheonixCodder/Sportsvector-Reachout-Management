# DECISIONS.md — Immutable Architecture & Operational Decision Ledger (ADRs)

> **GOVERNANCE RULE:** Every decision marked `STATUS: LOCKED` in this file was explicitly agreed upon with the user. **No future AI session may contradict, revert, or bypass any locked decision below without explicit user instruction to supersede that ADR.**

---

## ADR-001: Target Product vs. Parent Company Positioning
- **Date:** `2026-11-21` (Session 001)
- **Status:** `LOCKED`
- **Decision:** All B2B email outreach, lead generation, enrichment, and sales pipelines in this repository are built to sell **Vector Academy** (`https://academy.sportsvector.co/` — *"The Operating System for Sports Academies"* covering Communication, Finance, and General Management & Performance). **Sports Vector** (`https://sportsvector.co/`) is referenced as the parent AI sports intelligence company (Doha QSTP & Karachi) to establish institutional credibility and ecosystem depth.
- **Rationale:** Prevents agents from confusing the parent deep-tech computer-vision brand (`Sports Vector` / `Crictier`) with the B2B academy management SaaS (`Vector Academy`).

---

## ADR-002: 4-Tier Repository Architecture & Zero Root File Sprawl
- **Date:** `2026-11-21` (Session 001)
- **Status:** `LOCKED`
- **Decision:** The repository is structured into 4 strict tiers:
  1. **Root Brain:** `AGENTS.md` (with `PROFILE.md` embedded), `CLAUDE.md` (pointing to `AGENTS.md`), `PROFILE.md`, and `ARCHITECTURE.md`.
  2. **Memory & Specs:** `memory/` (`CURRENT_STATE.md`, `DECISIONS.md`, `OUTREACH_LEDGER.md`, `sessions/`) and `specs/` (`01..05-*.md`).
  3. **Resource Registries & Repo-Scoped MCPs:** `registries/` (`mailboxes.md`, `sheets-and-docs.md`, `calendly-and-links.md`, `apollo-sequences.md`), `.mcp.json`, and `.agents/plugins/vector-academy-mcp/`.
  4. **Services & Execution Pipelines:** `Services/` (cloned external tools + `docker-compose.yml`), `pipelines/` (modular parameterized scripts), and `data/` (`raw_maps/`, `enriched/`, `verified_batches/`, `cache/`).
- **Anti-Sprawl Prohibition:** Agents must **never** create ad-hoc `.py`, `.csv`, `.xlsx`, `.json`, or `.png` files in the root directory, and must **never** create numbered batch scripts (`apply_batch1.py`, `apply_batch2.py`).

---

## ADR-003: Strict Repo-Scoped MCP Isolation (`${VECTOR_ACADEMY_COMPOSIO_KEY}` & Apollo MCP)
- **Date:** `2026-11-21` (Session 001)
- **Status:** `LOCKED`
- **Decision:**
  - **Composio MCP** (`https://connect.composio.dev/mcp`) uses API key `${VECTOR_ACADEMY_COMPOSIO_KEY}`.
  - **Apollo MCP** uses `https://mcp.apollo.io/mcp`.
  - Both MCP configurations are strictly scoped to `<repo-root>` via `.mcp.json`, `.agents/plugins/vector-academy-mcp/mcp_config.json`, and `pipelines/config/settings.py`.
  - Agents must **never** modify global `~/.gemini/config/` MCP configs or alter sibling repositories (such as `ringassist`, which uses its own separate Composio API key).

---

## ADR-004: 6-Layer Email Verification Gate (`<2%` Bounce Ceiling, Target `0%`)
- **Date:** `2026-11-21` (Session 001)
- **Status:** `LOCKED`
- **Decision:** No contact may ever be enrolled into an Apollo sequence unless `safe_to_send == True` from our 6-Layer Verification Stack (`pipelines/verification/multi_layer_verifier.py`):
  1. Syntax, DNS, Google DoH MX, SPF/DMARC & Mail Gateway Fingerprinting (`M365`, `Google Workspace`, `Mimecast`, `Proofpoint`, `Barracuda`, `Mailinblack`).
  2. M365 Managed Tenant & User Enumeration check (`GetCredentialType` -> `IfExistsResult == 0` confirms existence; `IfExistsResult == 1` rejects non-existent mailbox immediately).
  3. Reacher (`Services/reacher` at `http://localhost:8081`).
  4. Truemail (`Services/truemail` at `http://localhost:8082`).
  5. Go Email Verifier (`Services/email-verifier` at `http://localhost:8083`).
  6. BounceBan Waterfall API + Zero-Cost Live-Website Attestation Fallback.
- **Anti-Fabrication Rule:** We never fabricate `<first-word-of-academy>.com` domains and never mark unverified synthesized guesses as `safe_to_send = True`.

---

## ADR-005: Zero-Credit Academy Decision-Maker Enrichment & Pain-Point Personalization
- **Date:** `2026-11-21` (Session 001)
- **Status:** `LOCKED`
- **Decision:** To preserve Apollo credits, we use `pipelines/enrichment/academy_enricher.py` + `Services/openserp` (`:7000`) + direct website crawling to discover academy decision-makers (`Owner`, `Founder`, `Managing Director`, `Academy Director`, `Technical Director`, `Head Coach`), extract academy metadata (`Sport Vertical`, `Age Groups/Squads`, `Venue/Facility Count`, `WhatsApp/Manual Registration Friction`), and generate a personalized opener around replacing scattered WhatsApp groups and manual fee/attendance tracking with Vector Academy.

---

## ADR-006: Modular Multi-Resource Registries in `registries/`
- **Date:** `2026-11-21` (Session 001)
- **Status:** `LOCKED`
- **Decision:** Because Vector Academy outreach involves multiple sender mailboxes, multiple Google Sheets & Docs, multiple Calendly links, and multiple Apollo sequences, every external resource ID must be registered in `registries/mailboxes.md`, `registries/sheets-and-docs.md`, `registries/calendly-and-links.md`, or `registries/apollo-sequences.md`. Scripts and agents read from these registries rather than hardcoding IDs across files.

---

## ADR-007: Strict Read-Only Protection on Existing Legacy Google Sheets & Google Docs
- **Date:** `2026-11-21` (Session 001)
- **Status:** `LOCKED`
- **Decision:** The existing 3 Google Spreadsheets (`Cricket Leadgen (Widad)` — `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU`, `sydney_verified_clubs` — `1pMuSsqGXZUv9mR4h1vW4d0A9BLXhFko1QMMQLIDQXro`, `bahrain_verified_clubs` — `1h9pcboz65GSvoaHhhbPkBZ8hFr25TP_k-P-7s4LHm0Q`) and the existing Google Doc (`Widad Crictier ReachOut` — `1-xttUGe7DkEIocbvgAglXKlGqCP-DDxMDn2P3Xlcpbg`) are **STRICTLY READ-ONLY**. Agents and scripts must **NEVER** modify, overwrite, or append to those 4 files. Any new master tracking tables, deduplicated lead queues, or enriched datasets must be written to **newly created Google Sheets** via Composio MCP (`sales@sportsvector.co`) and registered in `registries/sheets-and-docs.md`.

---

## ADR-008: 2-Sequence Architecture, Exclusive `sales@sportsvector.co` Sender, `$300/mo or $2,000/yr` Pricing & 5-Layer Personalization
- **Date:** `2026-11-22` (Session 002)
- **Status:** `LOCKED`
- **Decision:**
  1. **Exclusive Sender Mailbox:** All outbound sequences run strictly from **`sales@sportsvector.co`** (`25/day` on Sequence 1 + `25/day` on Sequence 2 = `50/day` total). No other sender email addresses may be used.
  2. **2-Sequence Limit Allocation (`783` Verified `Safe To Send = TRUE` Corporate Leads):**
     - **Sequence 1 (`350` Brand-New Uncontacted Corporate Leads · `5 Steps`):** Day 1, Day 3, Day 7, Day 12, Day 17 (`287` Football, `34` Padel, `29` Cricket).
     - **Sequence 2 (`433` Contacted-1x Follow-Up Corporate Leads · `4 Steps`):** Day 1, Day 4, Day 9, Day 14 (`393` Football, `39` Padel, `1` Cricket — continuing their June–August 2026 outreach thread).
  3. **Official Product Pricing:** **`$300 / month` or `$2,000 / year`** (saves `$1,600/year`), paired with a free demo and the **Vector Academy Subsidy Program** (`https://academy.sportsvector.co/subsidy-program`).
  4. **Winning Low-Friction Video CTA & Interested-Reply Google Drive Asset:** Cold emails use the proven *"Just reply 'yes' and I will send the demo video straight over—no meeting needed unless you want one"* CTA (keeping Drive links out of cold touches to protect deliverability). The moment a lead replies positively, we send the **Vector Academy Demo Videos Google Drive Folder** (`https://drive.google.com/drive/folders/1YKjonTeJnu6b2FtJ6VqELzwCtr0ule5i?usp=drive_link`).
  5. **5-Layer Per-Contact Personalization Engine (`pipelines/apollo_sync/generate_sequence_payloads.py`):** Pre-renders every step's Subject and Body for all `783` leads combining (1) Decision-Maker Name & Role, (2) Scraped Website Squad/Program Highlights, (3) Website Admin Friction, (4) Clean Word-Boundary Sport Vertical (`Football`, `Padel`, `Cricket`) + Historical 1st-Touch Date/Subject for Seq 2, and (5) Regional Language & Currency P.S. (`Arabic`, `Spanish`, `French`).

---

## ADR-009: Mailbox Daily Threshold Upgrade (`90/day`, `12/hr`) & Humanizer Integration (`2026-12-01`)
- **Status:** Accepted & Live
- **Decision:**
  1. Upgraded the mailbox-level send limits on `sales@sportsvector.co` (`6b0175ccab5430002047ffec`) from `email_daily_threshold: 50` (`6/hr`, `600s` spacing) to **`email_daily_threshold: 90` (`max_outbound_emails_per_hour: 12`, `seconds_delay_between_emails: 300`)** so that multi-step follow-ups (Step 2–5) and new Step 1 commercial leads both dispatch smoothly every day without starving new enrollments.
  2. Cloned `https://github.com/blader/humanizer.git` into `Services/humanizer/` and registered `.agents/skills/humanizer/SKILL.md` to humanize outbound copy and direct prospect replies.

---

## ADR-010: `email-marketing-bible` + `humanizer` Pipeline Integration & 6-Step Sequence Architecture (`2026-12-01`)
- **Status:** Accepted & Live
- **Decision:**
  1. Cloned `https://github.com/CosmoBlk/email-marketing-bible.git` into `Services/email-marketing-bible/` and installed `.agents/skills/email-marketing-bible/` alongside `.agents/skills/humanizer/`.
  2. Implemented `pipelines/copy_engine/humanizer_and_emb_linter.py` (`SPEC-06`) enforcing deterministic slot sanitization, zero fake `"Re:"` on `new_thread` steps, zero em/en dashes, zero colon-labeled bullet brochures, `EMB §5` + `humanizer §12` blacklist filtering, **`Sales Vector Team`** sign-off, and **`QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.`** compliance footer.
  3. Upgraded **both** live Apollo sequences (`Seq 1: 6b02f52f9d50b10018d555e1` and `Seq 2: 6b02f52e67a65f000c264494`) to a **6-Step (3-Thread × 2-Touch, 21-day)** humanized architecture (`45/day` per-step cap, `55/day` per-sequence cap, `90/day` mailbox cap).
