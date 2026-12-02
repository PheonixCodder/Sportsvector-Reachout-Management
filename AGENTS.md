# AGENTS.md — Vector Academy Master Operational Constitution & Memory Brain

> **SINGLE SOURCE OF TRUTH:** This file is the master operational brain for all AI agents (Antigravity, Claude Code, Cursor, subagents) operating inside `<repo-root>`.
> **[`CLAUDE.md`](./CLAUDE.md) points directly here.** Every session must follow the protocols, product profile, memory system, and architecture defined in this document.

---

## 1. Mandatory Session Lifecycle Protocol (Anti-Amnesia System)

This repository uses a strict **Spec-Driven + Cross-Session Memory Architecture** so that no context, decision, lead batch, mailbox state, or Google Sheet ID is ever lost between sessions.

### Phase A: Session Boot Sequence (Run at the Start of Every Session)
Before executing any command, writing any code, or modifying any campaign, you **MUST** inspect:
1. **[`memory/CURRENT_STATE.md`](./memory/CURRENT_STATE.md)** — Know what was completed in the last session, what services/containers are running, what batches are in progress, and what is queued next.
2. **[`memory/DECISIONS.md`](./memory/DECISIONS.md)** — Read the immutable Architecture Decision Records (ADRs). **You are strictly forbidden from contradicting, reverting, or changing any locked decision in `memory/DECISIONS.md` unless the user explicitly instructs you to supersede an ADR.**
3. **[`memory/OUTREACH_LEDGER.md`](./memory/OUTREACH_LEDGER.md)** — Check historical scraping batches, verification pass rates, enrolled Apollo contacts, bounce audits, and inbound replies.
4. **[`registries/`](./registries/)** — Check the active resource registries:
   - [`registries/mailboxes.md`](./registries/mailboxes.md) (Sender email accounts, Apollo Mailbox IDs, Composio Gmail IDs, daily caps, bounce health)
   - [`registries/sheets-and-docs.md`](./registries/sheets-and-docs.md) (Google Sheets IDs, Tab GIDs, Google Docs / Word Docs IDs)
   - [`registries/calendly-and-links.md`](./registries/calendly-and-links.md) (Calendly booking URLs, demo URLs, Subsidy Program URLs)
   - [`registries/apollo-sequences.md`](./registries/apollo-sequences.md) (Apollo Sequence IDs, step templates, custom fields, assigned mailboxes)
5. **[`ARCHITECTURE.md`](./ARCHITECTURE.md) & [`specs/`](./specs/)** — Consult the deep technical blueprint and the relevant spec file (`specs/01..05-*.md`) before running or modifying any pipeline.

### Phase B: Session Execution Rules (Anti-Sprawl & Determinism)
- **Zero Root Directory Sprawl:** Never create ad-hoc `.py`, `.csv`, `.xlsx`, `.json`, `.html`, or `.png` files in the root of `<repo-root>`.
  - Root is reserved strictly for: `README.md`, `AGENTS.md`, `CLAUDE.md`, `PROFILE.md`, `ARCHITECTURE.md`, `requirements.txt`, `.env` (gitignored), `.env.example`, `.mcp.json` (gitignored), `.mcp.example.json`, `.gitignore`, and the top-level directories (`Services/`, `pipelines/`, `registries/`, `specs/`, `memory/`, `data/`, `.agents/`).
- **No One-Off Batch Scripts (`apply_batch_1..43.py` is BANNED):** Never create numbered one-off scripts for each batch. All scripts in `pipelines/` must be parameterized CLI tools accepting `--region`, `--sport`, `--sheet-id`, `--tab`, `--batch-id`, or `--limit`.
- **No Shoot-and-Forget Operations:** Every external side-effect (scraping a city, verifying a batch, updating a Google Sheet tab, enrolling contacts into Apollo, cleaning an inbox) must be logged in `memory/OUTREACH_LEDGER.md` and `memory/CURRENT_STATE.md`.

### Phase C: Session Shutdown Sequence (Run Before Ending Any Session)
Before concluding a session where work was performed or decisions were made:
1. **Update [`memory/CURRENT_STATE.md`](./memory/CURRENT_STATE.md)** with the latest status, counts, and next priorities.
2. **Append/Update [`memory/OUTREACH_LEDGER.md`](./memory/OUTREACH_LEDGER.md)** if any leads were scraped, enriched, verified, or enrolled, or if replies/bounces were processed.
3. **Record New Decisions in [`memory/DECISIONS.md`](./memory/DECISIONS.md)** whenever a new strategic, architectural, copywriting, or targeting rule is agreed upon with the user.
4. **Update [`registries/*.md`](./registries/)** whenever a new mailbox, Google Sheet/tab, Google Doc, Calendly link, or Apollo sequence is created or modified.
5. **Write a Session Log in [`memory/sessions/YYYY-MM-DD-session-NNN.md`](./memory/sessions/)** summarizing what was discussed, what commands/pipelines ran, and what artifacts changed.

---

## 2. Embedded Company & Product Profile (`PROFILE.md`)

> *Synced with [`PROFILE.md`](./PROFILE.md). We sell **Vector Academy** (`https://academy.sportsvector.co/`), built by parent company **Sports Vector** (`https://sportsvector.co/`).*

### 2.1 Parent Company vs. Target Product
- **Target Product We Sell — Vector Academy (`https://academy.sportsvector.co/`):**
  - **Positioning:** *"The Operating System for Sports Academies — Engineered For Academies."*
  - **Core Value:** An all-in-one connected B2B SaaS platform that replaces scattered WhatsApp chats, Excel spreadsheets, paper attendance sheets, and manual fee collection with a unified platform for **Academy Owners, Coaches, Players/Parents, and Performance Teams**.
- **Parent Company — Sports Vector (`https://sportsvector.co/`):**
  - **Positioning:** *"Total Sports Strategy and Analytics."*
  - **Background:** Deep-tech AI sports intelligence and computer vision company operating out of **Doha (Qatar Science & Technology Park — QSTP)** and **Karachi (NIC Karachi)**.
  - **Backing & Partners:** Backed/supported by **QSTP**, **QRDI Council** (SBIG Award), **NIC Karachi**, **Google Cloud**, **Microsoft Azure**, **AWS**, **Cloudflare**, **PostHog**, and **ElevenLabs**. Trusted across elite organizations/members including **Aspire Zone**, **Qatar Cricket Association**, **Pakistan Super League (PSL)**, **Karachi Kings**, **Pakistan Cricket Board (PCB)**, **Cricket South Africa**, **Texas A&M University at Qatar**, **Stallions Cricket Academy**, **ProSports**, **Trans Media**, and **Flick Sportz**.
  - **Sibling Products (Credibility & Ecosystem Upsell):** **Crictier** (`crictier.com` — Planner, Strat, X, Trace/Broadcasting), **Vector Vision** (`vision.sportsvector.co` — mobile AI technique & movement analysis), **Vector Connect**, and **Padel Connect** (`padelconnect.sportsvector.co`).

### 2.2 Vector Academy's Three Core Pillars
1. **Pillar 01 — Communication (Replaces Scattered WhatsApp Groups):**
   - Connects coaches, parents, and players with structured updates, training schedules, automated pre-session RSVP prompts (*"Tomorrow · 4:00 PM · U-14 Football · Field A — Will Aarav attend? Yes / No"*), real-time attendance check-in alerts (*"✓ Aarav checked in · Field A · 3:58 PM"*), and direct coach feedback.
2. **Pillar 02 — Finance (Eliminates Fee Leakage & Manual Chasing):**
   - Full visibility into monthly academy revenue (e.g., *QAR 4,036 · +12%*), active athlete counts, invoices, outstanding balances, and instant per-player fee status (`Paid`, `Due`, `Overdue`) linked directly to player rosters and attendance.
3. **Pillar 03 — General Management & Performance (One Connected Command Center):**
   - Coordinates multi-sport squads (`U-12`, `U-14`, `U-16`), coaching staff activity, training sessions, venues/fields, automated post-session attendance notifications (`+12%` attendance trend), and longitudinal athlete performance metrics (e.g., *Sprint speed: 8.9 m/s*, *Passing accuracy: 90%*, *5-session streak*).

### 2.3 Key Conversion Hooks & ICP
- **Target Verticals:** Football/Soccer Academies, Cricket Academies, Padel & Tennis Academies, Basketball Academies, Swimming/Gymnastics/Martial Arts Academies, Multi-Sport Youth Clubs, and Private School/University Sports Programs.
- **Target Geographies:**
  - **MENA / GCC:** Qatar (Doha), UAE (Dubai, Abu Dhabi, Sharjah), Saudi Arabia (Riyadh, Jeddah, Dammam), Kuwait, Bahrain, Oman, Jordan, Egypt.
  - **International:** UK, Europe (Spain, Germany, France, Italy), Australia/Oceania, US/Canada, South Asia (Pakistan, India).
- **Target Decision-Makers:** Academy Owner, Founder, Co-Founder, Managing Director, CEO, Academy Director, Technical Director, Director of Coaching, General Manager, Head Coach.
- **High-Converting Angles:**
  1. *Operational Pain Angle:* Replacing 15+ team WhatsApp groups, manual roll-call sheets, and uncollected monthly tuition fees with one automated operating system.
  2. *Transparent Pricing & Subsidy Program Angle (`ADR-008`):* **`$300/month` or `$2,000/year`** (saving `$1,600/year`), plus inviting qualifying academies to apply for the **Vector Academy Subsidy Program** (`https://academy.sportsvector.co/subsidy-program`) or receive the **Vector Academy Demo Videos Google Drive Folder** (`https://drive.google.com/drive/folders/1YKjonTeJnu6b2FtJ6VqELzwCtr0ule5i?usp=drive_link`) upon replying *"yes"*.
  3. *Exclusive Sender Mailbox (`ADR-008`):* All outbound sequences send strictly from **`sales@sportsvector.co`** (`25/day` on Sequence 1 + `25/day` on Sequence 2 = `50/day` total).
  4. *Bilingual & Regional Fit:* Native English & Arabic (`العربية`) support, multi-currency invoicing, and zero technical setup required.

---

## 3. Repository Directory Architecture

```text
<repo-root>\
├── AGENTS.md                        # Master Operational Constitution & Embedded PROFILE.md
├── CLAUDE.md                        # Pointer file instructing Claude to read AGENTS.md
├── PROFILE.md                       # Canonical Vector Academy & Sports Vector Product Dossier
├── ARCHITECTURE.md                  # Full Technical Blueprint & End-to-End Pipeline Manual
├── .mcp.json                        # Repo-scoped MCP config (Composio ${VECTOR_ACADEMY_COMPOSIO_KEY} + Apollo)
├── .gitignore                       # Prevents committing raw CSV dumps, caches, and secrets
│
├── .agents/                         # Repo-Scoped Antigravity Customizations
│   ├── plugins.json                 # Registers the repo-local vector-academy-mcp plugin
│   ├── plugins/
│   │   └── vector-academy-mcp/
│   │       ├── plugin.json          # Plugin manifest scoped strictly to sportsvector
│   │       └── mcp_config.json      # Repo-scoped Composio + Apollo MCP server definitions
│   └── skills/
│       ├── google-maps-scraper/
│       │   └── SKILL.md             # Local skill pointing to Services/google-maps-scraper-kit
│       ├── humanizer/
│       │   └── SKILL.md             # Repo-scoped blader/humanizer 26-pattern AI-tell editor
│       └── email-marketing-bible/
│           ├── SKILL.md             # Repo-scoped CosmoBlk/email-marketing-bible manual & gates
│           └── references/          # Cold email, copy, deliverability, compliance & threshold rules
│
├── memory/                          # Tier 2: Cross-Session Memory & Audit Ledger
│   ├── CURRENT_STATE.md             # Live snapshot of current state, queues & next actions
│   ├── DECISIONS.md                 # Immutable Architecture Decision Records (ADR-001+)
│   ├── OUTREACH_LEDGER.md           # Chronological ledger of all batches, verifications & enrollments
│   └── sessions/                    # Per-session markdown logs
│       └── 2026-11-21-session-001.md
│
├── specs/                           # Tier 2: Spec-Driven Pipeline Contracts
│   ├── 01-scraping-and-discovery.md
│   ├── 02-email-verification-stack.md
│   ├── 03-enrichment-and-personalization.md
│   ├── 04-apollo-sequence-operations.md
│   ├── 05-composio-workspace-sync.md
│   └── 06-copywriting-humanizer-and-send-gates.md
│
├── registries/                      # Tier 3: Multi-Resource Registries (Synced via MCP)
│   ├── mailboxes.md                 # All connected sender mailboxes (Apollo + Composio Gmail)
│   ├── sheets-and-docs.md           # All Google Sheets, Tab GIDs, Google Docs & Word Docs
│   ├── calendly-and-links.md        # All Calendly booking URLs, demo links & CTAs
│   └── apollo-sequences.md          # All Apollo Sequences, IDs, step templates & caps
│
├── Services/                        # Tier 4A: External Cloned Repositories & Docker Stack
│   ├── docker-compose.yml           # Unified Docker Compose for all local services
│   ├── README.md                    # Service port map, startup commands & health checks
│   ├── google-maps-scraper-kit/     # Port 8080: Local Dockerized Google Maps Scraper + scrape.py
│   ├── openserp/                    # Port 7000: Cloned karust/openserp multi-engine SERP API
│   ├── reacher/                     # Port 8081: Cloned reacherhq/check-if-email-exists Rust verifier
│   ├── truemail/                    # Port 8082: Cloned truemail-rb/truemail Ruby email validator
│   ├── email-verifier/              # Port 8083: Cloned umuterturk/email-verifier Go library & server
│   ├── humanizer/                   # Cloned blader/humanizer (26-pattern AI-writing de-slop skill)
│   └── email-marketing-bible/       # Cloned CosmoBlk/email-marketing-bible (outbound & ESP safety bible)
│
├── pipelines/                       # Tier 4B: Modular, Parameterized Execution Scripts
│   ├── config/
│   │   └── settings.py              # Reads .mcp.json, service endpoints, and registry constants
│   ├── scraping/
│   │   └── academy_maps_scraper.py  # Multi-region, multi-sport Google Maps scraping orchestrator
│   ├── enrichment/
│   │   └── academy_enricher.py      # Zero-credit decision-maker discovery & custom opener generator
│   ├── verification/
│   │   └── multi_layer_verifier.py  # 6-Layer Email Verification Waterfall + BounceBan + Free Mode
│   ├── copy_engine/
│   │   └── humanizer_and_emb_linter.py # Deterministic Slot Sanitizer + 26-Pattern Humanizer & EMB Linter
│   ├── apollo_sync/
│   │   ├── generate_sequence_payloads.py # 6-Step humanized copy generator + Pre-Send Audit Packet
│   │   ├── prepare_apollo_batch.py  # Prepares 100% verified safe_to_send batches for Apollo enrollment
│   │   └── sync_rewritten_6step_sequences.py # Upgrades Apollo sequences to 6 steps & syncs active contacts
│   └── composio_sync/
│       └── workspace_manager.py     # Repo-scoped Composio MCP client (Gmail, Sheets, Docs, Calendly)
│
└── data/                            # Local working data store (structured, never dumped at root)
    ├── cache/                       # Permanent verification & domain caches (bounceban_cache.json, mx_cache.json)
    ├── raw_maps/                    # Raw CSV outputs from Services/google-maps-scraper-kit
    ├── enriched/                    # Enriched academy leads with decision-makers & custom openers
    └── verified_batches/            # Final 100% verified Apollo-ready enrollment CSVs
```

---

## 4. Repo-Scoped MCP Server Architecture (Composio & Apollo)

> **CRITICAL ISOLATION RULE:** All MCP configurations in this repository are strictly scoped to `<repo-root>` via [`.mcp.json`](./.mcp.json) and [`.agents/plugins/vector-academy-mcp/mcp_config.json`](./.agents/plugins/vector-academy-mcp/mcp_config.json). Never alter global `~/.gemini/config/` or `ringassist`'s API keys.

### 4.1 Composio MCP (`composio`)
- **Endpoint:** `https://connect.composio.dev/mcp`
- **Repo-Scoped Header:** `"x-consumer-api-key": "${VECTOR_ACADEMY_COMPOSIO_KEY}"`
- **Managed Toolkits:**
  1. **Gmail (`gmail`):** Monitor connected sender inboxes for prospect replies, bounce notifications (`mailer-daemon`), out-of-office messages, and thread history. Clean bounce clutter to Trash while preserving real prospect conversations.
  2. **Google Sheets (`googlesheets`):** Read and write master lead databases, regional tabs, enrichment columns, verification statuses, and outreach trackers registered in [`registries/sheets-and-docs.md`](./registries/sheets-and-docs.md).
  3. **Google Docs (`googledocs`):** Read and update sequence copybooks, academy sales playbooks, meeting briefings, and contract/subsidy documents registered in [`registries/sheets-and-docs.md`](./registries/sheets-and-docs.md).
  4. **Google Calendar (`googlecalendar`) & Calendly (`calendly`):** Track booked academy demo calls, manage booking links in [`registries/calendly-and-links.md`](./registries/calendly-and-links.md), and correlate inbound meetings with Apollo sequences.
  5. **Remote Workbench / Sandbox (`COMPOSIO_REMOTE_WORKBENCH` / `COMPOSIO_MULTI_EXECUTE_TOOL`):** Execute high-throughput batch updates to Google Sheets and Gmail.
- **Connection Verification Command:**
  ```powershell
  python pipelines/composio_sync/workspace_manager.py --status
  ```
  To generate OAuth connection links for any disconnected toolkit (`gmail`, `googlesheets`, `googledocs`, `googlecalendar`, `calendly`):
  ```powershell
  python pipelines/composio_sync/workspace_manager.py --connect gmail googlesheets googledocs googlecalendar calendly
  ```

### 4.2 Apollo MCP (`vector-academy-mcp_apollo-vector-academy`)
- **Endpoint:** `https://mcp.apollo.io/mcp` (Streamable HTTP + OAuth 2.0)
- **Repo-Scoped Server Name:** `vector-academy-mcp_apollo-vector-academy` (configured as `apollo-vector-academy` in `.agents/plugins/vector-academy-mcp/mcp_config.json` and `.mcp.json` so it stays 100% isolated from global `apollo` / `RingAssist`).
- **Authenticated Workspace:** `sales@sportsvector.co` (`Sales Vector`, `user_id: 6b0175cdab5430002048013e`, `team_id: 6b0175ccab5430002047ffed`).
- **CRITICAL RULE:** Always call tools on `ServerName: "vector-academy-mcp_apollo-vector-academy"` (never on the global `"apollo"` server, which belongs to RingAssist).
- **Reference Docs:** `https://docs.apollo.io/llms.txt`
- **Mandatory Apollo Operational Rules:**
  1. **Zero-Credit Protection:** Do **not** burn Apollo enrichment credits (`apollo_people_match`, `apollo_people_bulk_match`, `apollo_agent_bulk_enrich`) when our local Zero-Credit Enrichment Pipeline (`pipelines/enrichment/academy_enricher.py`) can discover and verify the decision-maker and email for free. Always ask user approval before calling any credit-consuming Apollo tool.
  2. **Mailbox Discovery First:** Always call `apollo_email_accounts_index` before enrolling contacts into any sequence, and verify the mailbox ID against [`registries/mailboxes.md`](./registries/mailboxes.md).
  3. **Sequence Verification:** Always call `apollo_emailer_campaigns_search` / `apollo_emailer_campaigns_show` and verify the sequence ID against [`registries/apollo-sequences.md`](./registries/apollo-sequences.md).
  4. **Deduplication & Account Creation:** Before creating a contact (`apollo_contacts_create` / `apollo_contacts_bulk_create`), search existing contacts (`apollo_contacts_search`) and create/link the corresponding Apollo Account (`apollo_accounts_create` / `apollo_accounts_bulk_create`) with the academy's clean corporate domain.
  5. **Verification Gate:** **Never** enroll a contact into an Apollo sequence unless `safe_to_send == True` from our 6-Layer Email Verification Waterfall (`pipelines/verification/multi_layer_verifier.py`).

---

## 5. The 4-Stage End-to-End Outreach Pipeline

### Stage 1: Multi-Region Academy Scraping & SERP Discovery
- **Spec:** [`specs/01-scraping-and-discovery.md`](./specs/01-scraping-and-discovery.md)
- **Tools:**
  1. **Local Google Maps Scraper (`Services/google-maps-scraper-kit` on `http://localhost:8080`):**
     - Runner: `python Services/google-maps-scraper-kit/scripts/scrape.py` or `python pipelines/scraping/academy_maps_scraper.py`
     - Extracts: Business Name, Full Address, Phone Number, Official Website URL, Direct Scraped Emails, Star Rating, Review Counts, Categories, Opening Hours, and `--socials` (Instagram, Facebook, LinkedIn).
  2. **OpenSERP (`Services/openserp` on `http://localhost:7000`) & Built-in Antigravity Web Search (`search_web`):**
     - Used to find academy LinkedIn company pages, decision-maker LinkedIn profiles (`site:linkedin.com/in/`), press releases, and academy websites when Google Maps lacks a website URL.

### Stage 2: Zero-Credit Decision-Maker Enrichment & AI Personalization
- **Spec:** [`specs/03-enrichment-and-personalization.md`](./specs/03-enrichment-and-personalization.md)
- **Runner:** `python pipelines/enrichment/academy_enricher.py`
- **How It Works:**
  1. **Decision-Maker Discovery:** Crawls the academy's official website (`/`, `/about`, `/about-us`, `/our-team`, `/team`, `/coaches`, `/management`, `/contact`, `/impressum`) and cross-references OpenSERP/LinkedIn to identify the **Owner, Founder, Managing Director, Academy Director, Technical Director, or Head Coach**.
  2. **Zero-Fabrication Corporate Domain Resolution:** Extracts the academy's true root corporate domain (or maps multi-branch academies to their verified parent academy/club domain). **Strictly forbids fabricating `<first-word>.com` guessed domains.**
  3. **Academy Metadata & Pain-Point Personalization:** Extracts the academy's **Sport Vertical(s)** (Football, Cricket, Padel, Basketball, Tennis, Multi-Sport), **Age Groups / Squads** (`U-8` to `U-18`, adult coaching, summer camps), and **Facility/Review Insights**, then generates a tailored opener focusing on replacing scattered WhatsApp groups and manual fee/attendance tracking with **Vector Academy**.

### Stage 3: 6-Layer Email Verification, Validation & Deliverability Stack
- **Spec:** [`specs/02-email-verification-stack.md`](./specs/02-email-verification-stack.md)
- **Runner:** `python pipelines/verification/multi_layer_verifier.py`
- **Hard Rule:** Maintain **`<2%` bounce rate** (target **`0%`**) across all connected sender mailboxes. Every email must pass through:
  1. **Layer 1 — Syntax, DNS, Google DoH MX, SPF/DMARC & Gateway Fingerprinting:** Validates RFC syntax, non-null MX records, SPF (`v=spf1`), DMARC (`v=DMARC1`), rejects disposable domains (`disify.com`) and role traps (`noreply@`, `privacy@`, `dpo@`, `hr@`, `billing@`), and fingerprints the receiving mail gateway:
     - *Microsoft 365 / Exchange Online* (`*.mail.protection.outlook.com`)
     - *Google Workspace* (`*.aspmx.l.google.com` / `*.google.com`)
     - *Enterprise Security Gateways* (`Mimecast`, `Proofpoint`, `Barracuda`, `Mailinblack`)
  2. **Layer 2 — M365-Managed / Office 365 Tenant & User Enumeration Check:** For domains hosted on Microsoft 365 (`mail.protection.outlook.com`), queries Microsoft's `GetCredentialType` / tenant federation endpoint to verify whether the domain is a valid M365 tenant and whether `firstname.lastname@domain.com` exists (`IfExistsResult == 0`) without sending an email or triggering a bounce.
  3. **Layer 3 — Reacher (`Services/reacher` at `http://localhost:8081`):** Rust-based deep SMTP, catch-all, disposable, role-account, and mailbox reachability verifier.
  4. **Layer 4 — Truemail (`Services/truemail` at `http://localhost:8082`):** Ruby configurable email validator (Regex, MX, MX-blacklist, and SMTP `RCPT TO` verification).
  5. **Layer 5 — Go Email Verifier (`Services/email-verifier` at `http://localhost:8083`):** Go verification microservice checking syntax, DNS/MX, disposable status, catch-all detection, and SMTP probing.
  6. **Layer 6 — BounceBan Waterfall API + Zero-Cost Live-Website Attestation Fallback:**
     - *Primary Mode (when BounceBan credits > 0):* Verifies catch-all and corporate mailboxes via BounceBan Waterfall API (`https://api-waterfall.bounceban.com/v1/verify/single`) with permanent disk caching (`data/cache/bounceban_cache.json`).
     - *Zero-Cost Free Mode Fallback:* If credits are `0` (or `--free-mode` is set), crawls the live corporate website (`/`, `/contact`, `/about`, `/team`, `/impressum`) and only marks `safe_to_send = True` if the email is literally attested on the live website or confirmed `IfExistsResult == 0` via M365 enumeration / local SMTP verifiers on non-catch-all domains. Never allows unverified synthesized guesses through.

### Stage 3.5: Anti-Slop Copywriting, Humanizer Linting & Pre-Send Safety Gate
- **Spec:** [`specs/06-copywriting-humanizer-and-send-gates.md`](./specs/06-copywriting-humanizer-and-send-gates.md)
- **Reference Engines & Skills:** [`Services/humanizer/`](./Services/humanizer) + [`Services/email-marketing-bible/`](./Services/email-marketing-bible) (mirrored in `.agents/skills/`)
- **Runner:** `python pipelines/copy_engine/humanizer_and_emb_linter.py` & `python pipelines/apollo_sync/generate_sequence_payloads.py --lint-strict`
- **Hard Rules (`ADR-010`):**
  1. **Untrusted Slot Sanitization:** Never inject raw scraped `Program Highlights`, `Name`, or `First_Touch_Date` values directly into copy; strip internal CRM notes (`prospect`, `review count`, `find email via`), reject geographic/role tokens masquerading as human first names, and strip invisible Unicode (`U+200B`, `U+E0000`).
  2. **6-Step (3-Thread × 2-Touch) Humanized Architecture:** Both Apollo sequences run 6 concise steps (`50–115` words on `new_thread` Steps 1, 3, 5; `30–85` words on `reply_to_thread` Steps 2, 4, 6) with **zero fake `"Re:"`** on `new_thread` steps, **zero em/en dashes** (`—`, `–`), **zero colon-labeled 3-bullet brochures**, **zero blacklisted AI words** (`EMB §5` + `humanizer §12`), `Sales Vector Team` sign-off, and `QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.` compliance footer.
  3. **Pre-Send Audit Packet & Circuit-Breakers:** Output `data/verified_batches/presend_audit_packet.md` (with `100%` lint pass + 5 full rendered samples) before mutating or enrolling multi-recipient batches, and halt cold sequence ramps if 7-day hard bounces reach `>=2.0%` or complaints reach `>=0.1%`.

### Stage 4: Apollo Sequence Enrollment & Composio Inbox/Sheet Sync
- **Specs:** [`specs/04-apollo-sequence-operations.md`](./specs/04-apollo-sequence-operations.md) & [`specs/05-composio-workspace-sync.md`](./specs/05-composio-workspace-sync.md)
- **Workflow:**
  1. Push enriched & verified rows to the registered Google Sheet tab via Composio MCP (`GOOGLESHEETS_VALUES_UPDATE`).
  2. Export the daily verified batch (`pipelines/apollo_sync/prepare_apollo_batch.py`).
  3. Create/match Apollo Accounts & Contacts, populate custom fields (`custom_pain_opener`, `sport_vertical`), and enroll into the target sequence in [`registries/apollo-sequences.md`](./registries/apollo-sequences.md).
  4. Monitor connected Gmail inboxes via Composio MCP for prospect replies, update [`memory/OUTREACH_LEDGER.md`](./memory/OUTREACH_LEDGER.md), and immediately pause/remove any bouncing or unsubscribing contact in Apollo.
