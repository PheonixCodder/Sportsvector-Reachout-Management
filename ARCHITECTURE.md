# ARCHITECTURE.md — Vector Academy Outreach, Intelligence & Memory System Blueprint

> **Master Architectural Reference:** This document explains the complete end-to-end architecture of the **Vector Academy** (`https://academy.sportsvector.co/`) outreach, enrichment, multi-layer verification, MCP integration, and cross-session memory system.

---

## 1. Architectural Philosophy: Why This System Exists

In legacy outreach repositories (such as `RingAssist`), ad-hoc tasks resulted in 180+ scattered scripts, dozens of unindexed CSV files at the workspace root, hardcoded spreadsheet IDs, and complete context amnesia whenever a new AI session started.

The **Vector Academy Outreach System** solves this permanently through **five core architectural pillars**:

1. **4-Tier Repository Topology:** Strict separation between:
   - **Tier 1 (Constitution & Product Brain):** `AGENTS.md`, `CLAUDE.md`, `PROFILE.md`, `ARCHITECTURE.md`
   - **Tier 2 (Cross-Session Memory & Immutable Specs):** `memory/` and `specs/`
   - **Tier 3 (Multi-Resource Registries & Repo-Scoped MCPs):** `registries/`, `.mcp.json`, and `.agents/plugins/vector-academy-mcp/`
   - **Tier 4 (External Services & Modular Execution Pipelines):** `Services/`, `pipelines/`, and `data/`
2. **Deterministic Cross-Session Memory Layer (`memory/`):** Every session reads `memory/CURRENT_STATE.md` and `memory/DECISIONS.md` on boot and updates `memory/CURRENT_STATE.md`, `memory/OUTREACH_LEDGER.md`, and `memory/sessions/YYYY-MM-DD-session-NNN.md` before shutdown.
3. **Multi-Resource Registry Architecture (`registries/`):** Supports unlimited sender mailboxes, Google Sheets, Google Docs, Word documents, Calendly links, and Apollo sequences without hardcoding IDs inside scattered scripts.
4. **Strict Repo-Scoped MCP Isolation:** Binds Composio (`${VECTOR_ACADEMY_COMPOSIO_KEY}`) and Apollo (`https://mcp.apollo.io/mcp`) exclusively to this repository so global settings and other repositories remain untouched.
5. **Zero-Bounce 6-Layer Email Verification & Zero-Credit Enrichment:** Protects domain reputation (`<2%` bounce hard cap, target `0%`) using open-source self-hosted verifiers (`Reacher`, `Truemail`, `Go Email Verifier`), Microsoft 365 tenant/mailbox enumeration, BounceBan API, and Live-Website Attestation.

---

## 2. Complete System Data Flow & Lifecycle

```mermaid
sequenceDiagram
    autonumber
    participant Agent as AI Agent (Reads AGENTS.md & memory/)
    participant GMaps as Services: Google Maps (:8080) & OpenSERP (:7000)
    participant Enrich as pipelines/enrichment/academy_enricher.py
    participant Verify as pipelines/verification/multi_layer_verifier.py
    participant Sheets as Composio MCP: Google Sheets & Docs
    participant Apollo as Apollo MCP: Accounts, Contacts & Sequences
    participant Gmail as Composio MCP: Gmail & Calendly
    participant Memory as memory/ (CURRENT_STATE + OUTREACH_LEDGER)

    Agent->>Memory: 1. Boot: Read CURRENT_STATE.md, DECISIONS.md & registries/*.md
    Agent->>GMaps: 2. Scrape sports academies by Sport + City/Region
    GMaps-->>Enrich: 3. Raw academy listings (Name, Website, Phone, Rating, Reviews, Socials)
    Enrich->>GMaps: 4. Crawl Academy Website (/about, /team, /contact) + Query OpenSERP LinkedIn
    Enrich-->>Verify: 5. Enriched Decision-Maker + Corporate Email + Custom Academy Pain Opener
    Verify->>Verify: 6. Run 6-Layer Waterfall (DNS/MX/Gateway -> M365 Enum -> Reacher/Truemail/Go -> BounceBan/Live-Site)
    Verify->>Verify: 7. Stage 3.5 Gate: Sanitize slots + Lint 6-step copy via Services/humanizer & email-marketing-bible
    Verify-->>Sheets: 8. Sync enriched & verified rows + 6-Step Humanized Copy to Master Google Sheet
    Verify-->>Apollo: 9. Enroll ONLY safe_to_send==True & lint_passed==True contacts into 6-Step Apollo Sequences
    Apollo->>Gmail: 10. Send 3-Thread x 2-Touch (6-Step) sequence emails from sales@sportsvector.co (90/day cap)
    Gmail-->>Agent: 11. Monitor replies, Calendly bookings & bounce logs via Composio MCP
    Agent->>Memory: 12. Shutdown: Log batch metrics in OUTREACH_LEDGER.md, CURRENT_STATE.md & sessions/
```

---

## 3. Deep-Dive: The 6-Layer Email Verification & Deliverability Stack

Before any contact is enrolled into an Apollo sequence, their email address **must** pass through `pipelines/verification/multi_layer_verifier.py`. An email is only marked `safe_to_send = True` when it clears our strict anti-bounce rules.

### Layer 1: Syntax, DNS, Google DoH MX, SPF/DMARC & Gateway Fingerprinting
- **RFC 5322 Syntax & Hygiene Filter:** Strips invisible Unicode markers, URL-encoding artifacts (`%20`, `u003e`), and file extensions (`.png`, `.svg`).
- **Role Trap & Vendor Blocklist:** Immediately rejects `noreply@`, `no-reply@`, `donotreply@`, `postmaster@`, `abuse@`, `privacy@`, `datenschutz@`, `dpo@`, `gdpr@`, `legal@`, `billing@`, `hr@`, `careers@`, `webmaster@`, and tech vendor domains (`sentry.io`, `wixpress.com`, `squarespace.com`, `godaddy.com`).
- **Fabricated First-Word Slug Detector:** Rejects legacy fabricated domains where an enricher guessed `<first-word-of-academy>.com` without matching the academy's verified website domain.
- **Live DNS-over-HTTPS (Google DoH) MX, SPF & DMARC Resolution:**
  - Queries `https://dns.google/resolve?name=<domain>&type=MX` and `type=TXT`.
  - Rejects domains with null MX (`0 .`) or missing MX records.
  - Checks for `v=spf1` and `v=DMARC1`.
- **Mail Gateway Fingerprinting:** Classifies every domain's receiving mail infrastructure from its MX records:
  - `m365`: `*.mail.protection.outlook.com` (Microsoft 365 / Exchange Online)
  - `google_workspace`: `*.aspmx.l.google.com`, `*.google.com`, `*.googlemail.com`
  - `mimecast`: `*.mimecast.com`, `*.mimecast.co.za`
  - `proofpoint`: `*.pphosted.com`
  - `barracuda`: `*.barracudanetworks.com`
  - `mailinblack`: `*.mailinblack.com`
  - `zoho`: `*.zoho.com`, `*.zoho.eu`
  - `custom_smtp`: Independent/cPanel/custom mail servers

### Layer 2: Microsoft 365 Managed Tenant & User Enumeration (`M365-Managed`)
Many sports academies, private schools, clubs, and sports federations use **Microsoft 365** (`*.mail.protection.outlook.com`), which often acts as catch-all or blocks raw port-25 SMTP probes from residential IPs.
- **Step 2A (Tenant Federation Check):** Queries `https://login.microsoftonline.com/<domain>/v2.0/.well-known/openid-configuration` or `GetUserRealm.srf` to confirm the domain is an active managed Azure AD / M365 tenant.
- **Step 2B (Non-Bouncing Mailbox Existence Check):** Sends a passive JSON POST to `https://login.microsoftonline.com/common/GetCredentialType` with `{"Username": "<email>"}` and inspects `IfExistsResult` and `ThrottleStatus`:
  - `IfExistsResult == 0`: **Mailbox definitively exists** inside the M365 tenant (`m365_user_exists = True`).
  - `IfExistsResult == 1`: **Mailbox does NOT exist** inside the M365 tenant (`m365_user_exists = False` -> immediately rejected as undeliverable, preventing a hard bounce!).
  - `IfExistsResult in (5, 6)` or throttled: Tenant hides directory enumeration; defers to Layer 3–6.

### Layer 3: Reacher (`Services/reacher` — `http://localhost:8081`)
- Cloned from `https://github.com/reacherhq/check-if-email-exists.git`.
- Rust-based HTTP microservice (`POST /v0/check_email`) that performs deep SMTP handshake analysis, catch-all detection (`is_catch_all`), disposable domain detection (`is_disposable`), role account classification (`is_role_account`), and inbox reachability (`is_reachable: safe | risky | invalid | unknown`).

### Layer 4: Truemail (`Services/truemail` — `http://localhost:8082`)
- Cloned from `https://github.com/truemail-rb/truemail.git`.
- Configurable Ruby validator supporting regex validation, MX validation, MX-blacklist filtering, and SMTP `RCPT TO` response parsing.

### Layer 5: Go Email Verifier (`Services/email-verifier` — `http://localhost:8083`)
- Cloned from `https://github.com/umuterturk/email-verifier.git`.
- High-concurrency Go verification library wrapped with an HTTP endpoint (`GET /verify?email=...`) that checks syntax, DNS/MX, disposable lists, Gravatar/account metadata, catch-all status, and SMTP deliverability.

### Layer 6: BounceBan Waterfall API + Zero-Cost Live-Website Attestation Fallback
- **Primary Mode (BounceBan API when credits > 0):**
  - Calls `https://api-waterfall.bounceban.com/v1/verify/single` to verify catch-all corporate domains and enterprise gateways.
  - Caches every verification result permanently in `data/cache/bounceban_cache.json` so we never pay twice for the same email.
- **Automatic Zero-Cost Free Mode Fallback (when BounceBan credits == 0 or `--free-mode`):**
  - Checks disposable status via `disify.com`.
  - If Layer 2 M365 Enumeration proved `IfExistsResult == 0` (mailbox definitively exists in M365), marks `safe_to_send = True`.
  - If Layer 3/5 local SMTP verifiers proved `is_reachable == "safe"` and `is_catch_all == False`, marks `safe_to_send = True`.
  - **Live Website Attestation:** Crawls the academy's live website (`/`, `/contact`, `/contact-us`, `/about`, `/about-us`, `/team`, `/coaches`, `/impressum`) and checks if the exact email address appears in the HTML or `mailto:` links. If published on their live website + valid MX + non-disposable, marks `safe_to_send = True` (`mode: free_mode_live_website`).
  - Any unattested synthesized guess (`first.last@domain`) that has not been confirmed by M365 enumeration, non-catch-all SMTP, or BounceBan is marked `safe_to_send = False` (`unverified_free_mode_synthesized`) so zero unverified guesses ever risk a bounce.

---

## 4. Deep-Dive: Zero-Credit Academy Decision-Maker & Personalization Engine

Located at `pipelines/enrichment/academy_enricher.py` and specified in [`specs/03-enrichment-and-personalization.md`](./specs/03-enrichment-and-personalization.md):

1. **Multi-Page Academy Website Crawler:**
   - Visits the academy's official website and automatically discovers internal links matching `about`, `team`, `coaches`, `staff`, `management`, `directors`, `founders`, `programs`, `squads`, `contact`, `impressum`.
2. **Decision-Maker Extraction (Website + OpenSERP LinkedIn Discovery):**
   - Extracts human names paired with academy leadership titles (`Founder`, `Co-Founder`, `Owner`, `Academy Owner`, `Managing Director`, `CEO`, `Academy Director`, `Technical Director`, `Director of Coaching`, `Head Coach`, `General Manager`).
   - When the website does not list a named founder/director, queries `Services/openserp` (`http://localhost:7000`) for `site:linkedin.com/in/ "<Academy Name>" ("Founder" OR "Owner" OR "Academy Director" OR "Technical Director" OR "Managing Director" OR "Head Coach")`.
3. **Academy Operational Profile Extraction:**
   - **Sports Offered (`sport_vertical`):** Detects whether the academy teaches `Football`, `Cricket`, `Padel`, `Tennis`, `Basketball`, `Swimming`, `Martial Arts`, `Gymnastics`, or `Multi-Sport`.
   - **Age Groups & Squads (`age_groups`):** Extracts youth cohorts (e.g., `U-6 to U-18`, `Grassroots & Elite Squads`, `Junior & Adult Coaching`, `Holiday Camps`).
   - **Booking/Admin Friction Signals:** Detects whether the academy currently relies on WhatsApp click-to-chat links (`wa.me/`, `api.whatsapp.com`), Google Forms (`forms.gle`), PDF registration forms, or manual contact forms.
4. **Tailored Personalization Generator (`custom_pain_opener`):**
   - Generates a natural, specific opener referencing their sport vertical, squad structure, and operational friction:
     - *If WhatsApp/Google Forms detected on site:* References how growing `[Sport]` academies with `[Age Groups]` often outgrow managing parent RSVPs across WhatsApp groups and chasing monthly fees manually—and shows how Vector Academy unifies automated attendance check-ins, fee tracking, and parent communication in one system.
     - *If multi-venue or high-review academy:* References coordinating coaches, session attendance, and monthly fee visibility across multiple `[Sport]` squads without spreadsheet admin.

---

## 4B. Deep-Dive: Anti-Slop Copy Engineering, `humanizer` De-Slop & `email-marketing-bible` Send-Safety Gate

Located at `pipelines/copy_engine/humanizer_and_emb_linter.py`, specified in [`specs/06-copywriting-humanizer-and-send-gates.md`](./specs/06-copywriting-humanizer-and-send-gates.md), and backed by [`Services/humanizer/`](./Services/humanizer) + [`Services/email-marketing-bible/`](./Services/email-marketing-bible):

1. **Interactive Agent Skill Layer (`.agents/skills/humanizer/` & `.agents/skills/email-marketing-bible/`):**
   - Loaded automatically when drafting 1-on-1 prospect replies or designing new campaign playbooks.
2. **Deterministic Python Batch Gate (`pipelines/copy_engine/humanizer_and_emb_linter.py`):**
   - **Slot Sanitizer (`sanitize_contact_slots`):** Scrubs internal CRM/scraper notes out of `Program Highlights`, validates `Name` against geographic/role false positives (`Abu Dhabi`, `Admin`, `Secretary`), normalizes `First_Touch_Date`, and strips zero-width/tag Unicode (`U+200B`, `U+E0000`).
   - **26-Pattern `humanizer` + `EMB` Linter (`lint_email_step`):** Enforces concise word bounds (`42–122` words on `new_thread` starters `Steps 1, 3, 5`; `26–98` words on `reply_to_thread` bumps `Steps 2, 4, 6`), bans fake `"Re:"` on `new_thread` steps, bans em/en dashes (`—`, `–`), bans colon-labeled 3-bullet feature lists, bans `EMB §5` & `humanizer §12` AI vocabulary, and verifies `Sales Vector Team` sign-off + `QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.` footer.
   - **Pre-Send Audit Packet (`presend_audit_packet.md`):** Generates a full `EMB §0` packet with audience counts, lint verification (`0` violations across `7,932` rendered steps), and 5 complete 6-step samples across Football, Padel, and Cricket.

---

## 5. Multi-Resource Registry System (`registries/`)

To handle **multiple mailboxes**, **multiple Google Sheets**, **multiple Google Docs / Word files**, **multiple Calendly links**, and **multiple Apollo Sequences**, the agent uses four structured Markdown registries in `registries/`:

| Registry File | What It Tracks | Synced With |
| :--- | :--- | :--- |
| [`registries/mailboxes.md`](./registries/mailboxes.md) | Every sender email address, Apollo Email Account ID, Composio Gmail Account Alias/ID, daily send cap, warmup status, bounce rate, and assigned verticals. | Apollo MCP (`apollo_email_accounts_index`) & Composio MCP (`gmail`) |
| [`registries/sheets-and-docs.md`](./registries/sheets-and-docs.md) | Every Google Spreadsheet ID, Tab Name, Tab GID, column schema, and purpose (e.g., MENA Academies, Europe Academies, Master Outreach Tracker), plus every Google Doc / Word doc (Sequence Copybook, Subsidy Program Guide, Contracts). | Composio MCP (`googlesheets`, `googledocs`) |
| [`registries/calendly-and-links.md`](./registries/calendly-and-links.md) | Every Calendly booking link (mapped by rep, region, or demo type), Vector Academy landing/demo links, and Subsidy Program application links. | Composio MCP (`calendly`, `googlecalendar`) |
| [`registries/apollo-sequences.md`](./registries/apollo-sequences.md) | Every Apollo Sequence ID, sequence name, target sport/region, step count (e.g., 6 automated email steps), daily send limit, and active contact count. | Apollo MCP (`apollo_emailer_campaigns_search`, `apollo_emailer_campaigns_show`) |

---

## 6. Cross-Session Memory & Spec-Driven Governance (`memory/` & `specs/`)

### How the Memory Layer Prevents Context Loss
1. **[`memory/CURRENT_STATE.md`](./memory/CURRENT_STATE.md):**
   - Always reflects the **exact present state** of the system.
   - Lists active Docker containers, connected MCP accounts, latest scraping/enrichment/verification batch status, active sequence metrics, and the prioritized Next Actions checklist.
2. **[`memory/DECISIONS.md`](./memory/DECISIONS.md):**
   - Stores numbered Architecture Decision Records (`ADR-001`, `ADR-002`, ...).
   - Once a decision is marked `STATUS: LOCKED`, no future agent session is allowed to deviate from it without explicit user authorization.
3. **[`memory/OUTREACH_LEDGER.md`](./memory/OUTREACH_LEDGER.md):**
   - The permanent audit trail of every batch scraped, enriched, verified, and enrolled into Apollo, plus every inbox audit and prospect reply.
4. **[`memory/sessions/YYYY-MM-DD-session-NNN.md`](./memory/sessions/):**
   - Chronological session journals so any future agent can trace *when* and *why* any change occurred.
