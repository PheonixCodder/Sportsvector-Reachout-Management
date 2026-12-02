# Vector Academy (`sportsvector`) — Autonomous B2B Outbound, Intelligence & Operations System

> **Target Product:** **[Vector Academy](https://academy.sportsvector.co/)** — *"The Operating System for Sports Academies — Engineered For Academies"*
> **Parent Company:** **[Sports Vector](https://sportsvector.co/)** — *"Total Sports Strategy and Analytics"* (QSTP Doha, Qatar & NIC Karachi)
> **Master AI Constitution:** Every AI agent (Google Antigravity, Claude Code, Cursor) operating in this repository **must** follow [`AGENTS.md`](./AGENTS.md) and boot from [`memory/CURRENT_STATE.md`](./memory/CURRENT_STATE.md).

---

## Table of Contents

1. [System Purpose & Product Context](#1-system-purpose--product-context)
2. [Teammate Onboarding & 3-Command Setup (Windows, macOS & Linux)](#2-teammate-onboarding--3-command-setup-windows-macos--linux)
3. [4-Tier Repository Architecture & Directory Map](#3-4-tier-repository-architecture--directory-map)
4. [End-to-End 6-Stage Outreach & Operations Flow](#4-end-to-end-6-stage-outreach--operations-flow)
   - [Stage 1: Multi-Region Academy Scraping & SERP Discovery](#stage-1-multi-region-academy-scraping--serp-discovery)
   - [Stage 2: Zero-Credit Decision-Maker Enrichment & Personalization](#stage-2-zero-credit-decision-maker-enrichment--personalization)
   - [Stage 3: 6-Layer Email Verification & Deliverability Waterfall](#stage-3-6-layer-email-verification--deliverability-waterfall)
   - [Stage 3.5: Anti-Slop Copy Engineering, Humanizer & Send-Safety Gate](#stage-35-anti-slop-copy-engineering-humanizer--send-safety-gate)
   - [Stage 4: Apollo 6-Step Sequence Sync, Prioritization & Enrollment](#stage-4-apollo-6-step-sequence-sync-prioritization--enrollment)
   - [Stage 5: Composio Workspace Sync, Inbox Triage & Response Dossiers](#stage-5-composio-workspace-sync-inbox-triage--response-dossiers)
5. [6-Step (`3-Thread × 2-Touch`) Sequence Blueprint & Reply SOP](#5-6-step-3-thread--2-touch-sequence-blueprint--reply-sop)
6. [Exhaustive Catalog of All 21 Python Pipelines (`pipelines/`)](#6-exhaustive-catalog-of-all-21-python-pipelines-pipelines)
7. [Vendored `Services/` Stack & Docker Operations](#7-vendored-services-stack--docker-operations)
8. [Bundled AI Agent Skills & Repo-Scoped MCP Isolation (`.agents/`)](#8-bundled-ai-agent-skills--repo-scoped-mcp-isolation-agents)
9. [Cross-Session Memory, Registries & Locked ADRs (`ADR-001`–`ADR-010`)](#9-cross-session-memory-registries--locked-adrs-adr-001adr-010)
10. [Day-to-Day Playbooks ("How Do I Do X?")](#10-day-to-day-playbooks-how-do-i-do-x)

---

## 1. System Purpose & Product Context

This repository powers the end-to-end B2B lead discovery, zero-credit decision-maker enrichment, 6-layer email verification, anti-AI-slop copy generation, live Apollo sequence orchestration, Google Sheets/Docs synchronization, and inbound reply management for **Vector Academy**.

### What Vector Academy Sells
**Vector Academy** (`https://academy.sportsvector.co/`) replaces scattered WhatsApp groups, Excel spreadsheets, paper roll-calls, and manual tuition chasing with one connected operating system across three pillars:

| Pillar | Operational Pain Replaced | Core Vector Academy Capabilities |
| :--- | :--- | :--- |
| **01. Communication** | 15+ fragmented team WhatsApp groups & missed schedule changes | Structured parent/player updates, automated pre-session RSVP prompts (*"Will Aarav attend? Yes / No"*), real-time check-in alerts, and direct coach feedback |
| **02. Finance** | Uncollected monthly fees, manual bank-transfer chasing & spreadsheet drift | Live monthly revenue dashboards, automated invoicing, multi-currency billing, and per-player fee status (`Paid`, `Due`, `Overdue`) tied to rosters |
| **03. Management & Performance** | Disconnected squad lists, venue conflicts & zero player progress visibility | Multi-sport squad management (`U-8` to `U-18` + adult clinics), coach scheduling, attendance trend tracking, and longitudinal player progress cards |

### Commercial Offer, Pricing & Guardrails
- **Target ICP:** Commercial Football/Soccer Academies, Cricket Coaching Academies, Padel & Tennis Clubs, Basketball/Swimming/Multi-Sport Youth Academies, and Private School Sports Programs across **MENA/GCC** (Qatar, UAE, Saudi Arabia, Bahrain, Kuwait, Oman, Egypt, Jordan), **UK/Europe**, **Australia/NZ**, **North America**, and **South Asia**.
- **Target Decision-Makers:** Founder, Academy Owner, Managing Director, CEO, Academy Director, Technical Director, Director of Coaching, General Manager, Head Coach.
- **Official Pricing (`ADR-008`):** **`$300 / month`** or **`$2,000 / year`** (saves `$1,600/year`), plus the **[Vector Academy Subsidy Program](https://academy.sportsvector.co/subsidy-program)** for qualifying youth development academies.
- **Credibility & Ecosystem Backing:** Built at **Qatar Science & Technology Park (QSTP)** and **NIC Karachi**; backed by **QRDI Council**, **Google Cloud**, **Microsoft Azure**, and **AWS**; trusted across **Aspire Zone**, **Qatar Cricket Association (QCA)**, **Pakistan Super League (PSL)**, **PCB**, **Cricket South Africa**, and sibling platforms **Crictier**, **Vector Vision**, and **Padel Connect**.
- **Exclusive Sender & Deliverability Rule (`ADR-004`, `ADR-008`, `ADR-009`):** All outbound sequences send strictly from **`sales@sportsvector.co`** (`90 emails/day` cap, `12/hour`, `300s` spacing) with a hard **`< 2.0%` bounce ceiling** (target `0.0%`).

---

## 2. Teammate Onboarding & 3-Command Setup (Windows, macOS & Linux)

Everything needed to operate this system—including all 7 service codebases in `Services/`, all 4 AI skills in `.agents/skills/`, all 21 Python pipelines, verified batch CSVs, and sync checkpoints—is bundled directly inside this Git repository with **zero machine-specific paths** and **zero external submodule headaches**.

### Prerequisites
1. **Python 3.10+** (`python --version`) and `pip`
2. **Git**
3. **Docker Desktop** *(optional — only needed when running local Google Maps scraping on `:8080`, OpenSERP on `:7000`, or local Rust/Ruby/Go SMTP verifiers on `:8081–8083`)*
4. **Team API Keys** (obtain `VECTOR_ACADEMY_COMPOSIO_KEY` and optional `BOUNCEBAN_API_KEY` from the team lead)

### Step-by-Step Setup After Cloning
```bash
# 1. Clone the repository
git clone https://github.com/PheonixCodder/Sportsvector-Reachout-Management.git sportsvector
cd sportsvector

# 2. Install Python dependencies (core pipelines use Python stdlib + python-docx)
pip install -r requirements.txt

# 3. Run the one-command workspace bootstrapper
python pipelines/config/setup_workspace.py \
  --composio-key "<VECTOR_ACADEMY_COMPOSIO_KEY>" \
  --bounceban-key "<BOUNCEBAN_API_KEY>"
```

### What `setup_workspace.py` Configures Automatically
1. **Creates Local `.env` (Gitignored):** Copies [`.env.example`](./.env.example) to `.env` and writes your `VECTOR_ACADEMY_COMPOSIO_KEY`, `BOUNCEBAN_API_KEY`, and local service URLs.
2. **Generates Repo-Scoped MCP Configs (Gitignored):** Renders both `.mcp.json` (used by **Claude Code** & **Cursor**) and `.agents/plugins/vector-academy-mcp/mcp_config.json` (used by **Google Antigravity**) from their `.example.json` templates. Because these configs live inside the repo root and namespace Apollo as `apollo-vector-academy`, they **never collide** with any other project or global `~/.gemini` / `~/.claude` config on your computer.
3. **Validates Local Directories & Copy Engine:** Ensures `data/cache/`, `data/raw_maps/`, `data/enriched/`, `data/verified_batches/`, and `Services/google-maps-scraper-kit/gmapsdata/` exist, then runs `humanizer_and_emb_linter.py --self-test`.
4. **Verifies Live Composio Workspace Connectivity:** Calls `workspace_manager.py --status` to confirm active OAuth connections for `gmail`, `googlesheets`, `googledocs`, `googlecalendar`, and `apollo` under `sales@sportsvector.co`.
5. **First-Time Direct Apollo MCP Sign-In:** The first time your AI IDE invokes a `vector-academy-mcp_apollo-vector-academy` MCP tool, complete the browser OAuth prompt logged in as `sales@sportsvector.co`.

---

## 3. 4-Tier Repository Architecture & Directory Map

To prevent root file sprawl (`apply_batch_1..43.py`), lost spreadsheet IDs, and cross-session AI amnesia, this repository enforces a strict **4-Tier Topology**:

```text
sportsvector/
├── README.md                        # Exhaustive Team & Engineering Operations Manual (this file)
├── AGENTS.md                        # Tier 1: Master AI Operational Constitution & Embedded Product Profile
├── CLAUDE.md                        # Tier 1: Pointer instructing Claude Code to follow AGENTS.md
├── PROFILE.md                       # Tier 1: Canonical Vector Academy & Sports Vector Product Dossier
├── ARCHITECTURE.md                  # Tier 1: Deep Technical Blueprint & Subsystem Reference
├── requirements.txt                 # Python dependencies (python-docx; core pipelines use stdlib)
├── .env.example                     # Tracked environment variable template (copy to gitignored .env)
├── .mcp.example.json                # Tracked MCP config template (rendered to gitignored .mcp.json)
├── .gitignore                       # Protects .env, .mcp.json, raw scraper dumps & build caches
│
├── .agents/                         # Repo-Scoped AI Customizations (Auto-loaded by Antigravity / IDEs)
│   ├── plugins.json                 # Registers .agents/plugins
│   ├── skills.json                  # Registers .agents/skills
│   ├── plugins/
│   │   └── vector-academy-mcp/      # Isolated Composio + apollo-vector-academy MCP plugin
│   │       ├── plugin.json
│   │       └── mcp_config.example.json
│   └── skills/
│       ├── humanizer/               # 26-pattern AI-writing de-slop skill (blader/humanizer v4.0.0)
│       ├── email-marketing-bible/   # Outbound copy, deliverability & send-gate rules (v2.8.4)
│       ├── google-maps-scraper/     # Skill controlling local Google Maps Scraper (:8080)
│       └── outreach-system-architect/ # Reusable 4-Tier bootstrapper for spinning up new outreach repos
│
├── memory/                          # Tier 2: Cross-Session Anti-Amnesia Memory & Audit Ledger
│   ├── CURRENT_STATE.md             # Live snapshot of active sequences, counts, queues & next actions
│   ├── DECISIONS.md                 # Immutable Architecture Decision Records (ADR-001 through ADR-010)
│   ├── OUTREACH_LEDGER.md           # Chronological ledger of every scrape, verification, sync & reply
│   └── sessions/                    # Timestamped per-session engineering & campaign logs
│
├── specs/                           # Tier 2: Spec-Driven Pipeline Contracts
│   ├── 01-scraping-and-discovery.md
│   ├── 02-email-verification-stack.md
│   ├── 03-enrichment-and-personalization.md
│   ├── 04-apollo-sequence-operations.md
│   ├── 05-composio-workspace-sync.md
│   └── 06-copywriting-humanizer-and-send-gates.md
│
├── registries/                      # Tier 3: Canonical Multi-Resource ID Registries
│   ├── mailboxes.md                 # Sender accounts, Apollo mailbox IDs, caps & bounce health
│   ├── sheets-and-docs.md           # Master Read/Write Sheet, Read-Only Legacy Sheets & Google Docs
│   ├── calendly-and-links.md        # Demo Drive folder, Subsidy URL, landing pages & booking links
│   └── apollo-sequences.md          # Live Apollo sequence IDs, step cadences & custom field schemas
│
├── Services/                        # Tier 4A: Vendored External Engines & Unified Docker Stack
│   ├── docker-compose.yml           # Single compose stack for Scraping, SERP & SMTP Verification
│   ├── README.md                    # Port map & container startup reference
│   ├── google-maps-scraper-kit/     # Port 8080: gosom Google Maps Scraper + zero-dep scripts/scrape.py
│   ├── openserp/                    # Port 7000: Multi-engine Google/Bing/DuckDuckGo SERP API
│   ├── reacher/                     # Port 8081: Rust deep SMTP, catch-all & reachability verifier
│   ├── truemail/                    # Port 8082: Ruby regex/MX/SMTP RCPT TO email validator
│   ├── email-verifier/              # Port 8083: Go syntax/DNS/disposable/SMTP verifier
│   ├── humanizer/                   # Vendored blader/humanizer repository & validator
│   └── email-marketing-bible/       # Vendored CosmoBlk/email-marketing-bible reference manual
│
├── pipelines/                       # Tier 4B: 21 Modular, Parameterized Python CLI Pipelines
│   ├── config/                      # settings.py (.env + MCP loader) & setup_workspace.py
│   ├── scraping/                    # Google Maps & multi-engine SERP discovery runners
│   ├── enrichment/                  # Zero-credit website crawler, DM finder & generic-email upgrader
│   ├── verification/                # 6-Layer Email Verification Waterfall + M365 enumeration
│   ├── copy_engine/                 # Slot Sanitizer + 26-Pattern Humanizer & EMB Linter
│   ├── apollo_sync/                 # 6-Step payload generator, commercial prioritizer, wave enroller & live sync
│   └── composio_sync/               # Workspace OAuth manager & Google Doc / .docx response exporter
│
└── data/                            # Structured Data Store (Zero files ever dumped at repo root)
    ├── cache/                       # Sync checkpoints & batch audit JSONs (heavy API caches gitignored)
    ├── raw_maps/                    # Raw Google Maps CSV dumps (gitignored via .gitkeep)
    ├── enriched/                    # 4 segmented Master Queues (Brand-New, Follow-Up, Replied, High-Fit)
    └── verified_batches/            # 100% verified Safe-To-Send Apollo CSVs, Audit Packet & .docx Dossier
```

---

## 4. End-to-End 6-Stage Outreach & Operations Flow

```mermaid
flowchart TD
    A["Stage 1: Multi-Region Discovery<br/>Google Maps (:8080) + OpenSERP (:7000)"] --> B["Stage 2: Zero-Credit Enrichment<br/>Multi-Page Website Crawl + LinkedIn X-Ray"]
    B --> C["Stage 3: 6-Layer Verification Waterfall<br/>DoH MX/SPF + M365 Enum + SMTP + BounceBan/Live-Site"]
    C -->|Safe To Send == FALSE| X["Held / Blocked Queue<br/>Zero Bounce Risk"]
    C -->|Safe To Send == TRUE| D["Stage 3.5: Anti-Slop Copy Gate<br/>Slot Sanitizer + 26-Pattern Humanizer & EMB Linter"]
    D -->|0 Lint Violations| E["Stage 4: Master Sheet & Live Apollo Sync<br/>15 Custom Fields · Seq 1 & Seq 2 (6 Steps · 90/day)"]
    E --> F["Stage 5: Inbox Monitoring & Reply Triage<br/>Demo Video Replies · Redirects · Google Doc + .docx Dossier"]
    F --> G["Cross-Session Memory Update<br/>CURRENT_STATE.md + OUTREACH_LEDGER.md + sessions/"]
```

### Stage 1: Multi-Region Academy Scraping & SERP Discovery
- **Specification:** [`specs/01-scraping-and-discovery.md`](./specs/01-scraping-and-discovery.md)
- **What It Does:**
  1. Queries the Dockerized **Google Maps Scraper** (`http://localhost:8080`) by city + sport keyword (e.g., `"football academy in Doha Qatar"`, `"padel club in Riyadh"`, `"cricket coaching academy in London"`) with website email extraction and `--socials` enabled.
  2. Supplements Maps results with **OpenSERP** (`http://localhost:7000`) and multi-engine SERP queries to uncover newly opened clubs, federation member directories, and decision-maker LinkedIn profiles (`site:linkedin.com/in/`).
  3. Deduplicates every discovered domain and email against existing Master Queues in `data/enriched/` so no academy is ever scraped or enrolled twice.

### Stage 2: Zero-Credit Decision-Maker Enrichment & Personalization
- **Specification:** [`specs/03-enrichment-and-personalization.md`](./specs/03-enrichment-and-personalization.md)
- **What It Does (Without Burning Paid Apollo Enrichment Credits):**
  1. **Deep Multi-Subpage Crawl:** Fetches up to 8 internal pages per academy website (`/`, `/about`, `/about-us`, `/our-team`, `/team`, `/coaches`, `/staff`, `/contact`, `/impressum`).
  2. **Decision-Maker & Personal Inbox Upgrade:** Identifies human Founders, Academy Directors, Technical Directors, and Head Coaches, and upgrades generic `info@` addresses to verified personal/leadership inboxes (`firstname@`, `first.last@`, `director@`) whenever provable.
  3. **Zero-Fabrication Domain Rule:** Extracts the academy's true root corporate domain directly from its verified website URL—strictly forbidding guessed `<first-word>.com` domains.
  4. **Operational Friction Profiling:** Detects sport vertical (`Football`, `Padel`, `Cricket`), squad cohorts (`U-8 to U-18`, `court clinics`, `holiday camps`), and admin friction signals (`wa.me/` WhatsApp links, Google Forms, manual PDF registration) to populate tailored personalization slots.

### Stage 3: 6-Layer Email Verification & Deliverability Waterfall
- **Specification:** [`specs/02-email-verification-stack.md`](./specs/02-email-verification-stack.md)
- **Hard Gate:** No contact can enter Apollo unless `Safe To Send == TRUE` (`multi_layer_verifier.py`).

| Layer | Engine | What It Checks & Blocks |
| :---: | :--- | :--- |
| **Layer 1** | Native Python + Google DoH (`dns.google`) | Validates RFC 5322 syntax, strips URL/HTML artifacts, blocks role traps (`noreply@`, `privacy@`, `dpo@`, `hr@`, `billing@`) & website-builder domains (`wixpress.com`, `sentry.io`), verifies non-null MX + SPF/DMARC, and fingerprints the receiving gateway (`m365`, `google_workspace`, `mimecast`, `proofpoint`, `barracuda`, `zoho`, `custom_smtp`). |
| **Layer 2** | Microsoft 365 `GetCredentialType` | For `*.mail.protection.outlook.com` domains, queries Microsoft's login federation endpoint without sending an email: `IfExistsResult == 0` proves the exact user mailbox exists; `IfExistsResult == 1` immediately blocks non-existent M365 users before a hard bounce can happen. |
| **Layer 3** | `Services/reacher` (`:8081`) | Rust deep SMTP handshake verifier checking `is_reachable`, `is_catch_all`, `is_disposable`, and `is_role_account`. |
| **Layer 4** | `Services/truemail` (`:8082`) | Ruby validator checking regex, MX, MX-blacklist, and SMTP `RCPT TO` responses. |
| **Layer 5** | `Services/email-verifier` (`:8083`) | High-concurrency Go syntax, DNS/MX, disposable, catch-all, and SMTP probe microservice. |
| **Layer 6** | BounceBan Waterfall API + Live-Website Attestation | Uses BounceBan API (cached permanently in `data/cache/bounceban_cache.json`) when credits > 0; automatically falls back to **Zero-Cost Free Mode** (`disify.com` disposable check + M365 `IfExistsResult == 0` proof + Live-Website HTML/`mailto:` attestation crawl) when credits == 0. Unattested guesses are strictly held back (`Safe To Send = FALSE`). |

### Stage 3.5: Anti-Slop Copy Engineering, Humanizer & Send-Safety Gate
- **Specification:** [`specs/06-copywriting-humanizer-and-send-gates.md`](./specs/06-copywriting-humanizer-and-send-gates.md)
- **Powered By:** `Services/humanizer` (`blader/humanizer` v4.0.0) + `Services/email-marketing-bible` (`CosmoBlk/email-marketing-bible` v2.8.4) via `pipelines/copy_engine/humanizer_and_emb_linter.py`.
- **Two Mandatory Quality Gates:**
  1. **Deterministic Slot Sanitizer (`sanitize_contact_slots`):**
     - Scrubs internal CRM/scraper notes (`"Coach George named; 126 reviews..."`, `"find email via..."`) out of `Program Highlights` and falls back to clean sport-specific phrasing.
     - Rejects geographic/role tokens (`"Abu"` from `"Abu Dhabi"`, `"Admin"`, `"Secretary"`, `"Leadership Team"`) in `Name` so greetings fall back cleanly to `Hi {{Clean_Company}} team,`.
     - Normalizes historical touch dates (`"in July"` vs `"earlier this year"`, preventing `"on recently"` grammar bugs) and strips invisible zero-width/tag Unicode (`U+200B`, `U+FEFF`, `U+E0000`).
  2. **26-Pattern Humanizer & EMB Linter (`lint_email_step`):**
     - Enforces cold-email word-count sweet spots (`42–122` words on `new_thread` starters; `26–98` words on `reply_to_thread` bumps).
     - Blocks fake `"Re:"` / `"Fwd:"` prefixes on `new_thread` steps (`Steps 1, 3, 5`).
     - Blocks em dashes (`—`), spaced en dashes (` – `), colon-labeled 3-bullet feature lists, ALL-CAPS words, `>`1 exclamation mark, and blacklisted AI vocabulary (`delve`, `streamline`, `seamless`, `leverage`, `unlock`, `game-changer`, `tapestry`, etc., while masking legitimate proper academy names like *"Dynamic Footy Skills"*).
     - Verifies `Sales Vector Team` sign-off and physical postal + opt-out footer (`QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.`) on every `new_thread` starter.
     - Outputs a human-readable **Pre-Send Audit Packet** at [`data/verified_batches/presend_audit_packet.md`](./data/verified_batches/presend_audit_packet.md).

### Stage 4: Apollo 6-Step Sequence Sync, Prioritization & Enrollment
- **Specification:** [`specs/04-apollo-sequence-operations.md`](./specs/04-apollo-sequence-operations.md)
- **How Live Apollo Orchestration Works:**
  1. **Commercial Prioritization (`prioritize_commercial_academies.py`):** Pauses grassroots/volunteer community clubs where volunteer committees lack SaaS budgets, keeping **`968` high-converting commercial academies** active and prioritized in order: **MENA/GCC -> Padel & Cricket -> Named Decision-Makers -> Global Commercial Football Academies**.
  2. **15 Per-Contact Custom Fields:** Every contact in Apollo carries pre-rendered, linted `Step_1_Subject` through `Step_6_Body` + `Sport_Vertical`, `City_Country`, and `Custom_Opener` inside `typed_custom_fields`, so Apollo templates simply render `{{contact.step_1_body}}` with `include_signature: false`.
  3. **Rate-Limit-Safe Checkpointing (`sync_rewritten_6step_sequences.py`):** Respects Apollo's `50/min`, `200/hour`, and `600/24h` API limits automatically using `data/cache/rewrite_6step_sync_checkpoint.json`—resuming cleanly from the exact contact where the previous window stopped while burning `0` search API calls.

### Stage 5: Composio Workspace Sync, Inbox Triage & Response Dossiers
- **Specification:** [`specs/05-composio-workspace-sync.md`](./specs/05-composio-workspace-sync.md)
- **What It Manages:**
  1. **Master Google Sheet (`1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw`):** Syncs all 6 operational tabs (`Brand New Uncontacted Leads`, `Contacted 1x (Follow-Up Queue)`, `Verified By Sport`, `Sequence Copybook & Reply Playbook`, `Replied & Do-Not-Auto-Enroll`, `High-Fit Needs Email Enrichment`) while keeping legacy sheets 100% untouched (`ADR-007`).
  2. **Gmail Inbox Hygiene:** Monitors `sales@sportsvector.co` for prospect replies, referrals/redirects, unsubscribes, and `mailer-daemon` NDR bounces (marking bounced contacts `bounced` in Apollo and moving NDR clutter to Gmail Trash while preserving every real human reply thread).
  3. **Executive Outreach Responses Dossier (`export_outreach_responses_doc.py`):** Exports 100% of verbatim inbound sequence responses to both a live Google Doc (`1XEqjEOtco_J5ooDSpxz9iXRTwq16kWbaf2SMkP3un5I`) and a formatted local Word file ([`data/verified_batches/Vector_Academy_Outreach_Responses.docx`](./data/verified_batches/Vector_Academy_Outreach_Responses.docx)).

---

## 5. 6-Step (`3-Thread × 2-Touch`) Sequence Blueprint & Reply SOP

Both live Apollo sequences (**Seq 1 Cold:** `6b02f52f9d50b10018d555e1` and **Seq 2 Follow-Up:** `6b02f52e67a65f000c264494`) use a **3-Thread × 2-Touch** architecture over 21 days so emails stay short, thread naturally in Gmail/Outlook, and never stack 6 unread replies in a single stale thread:

| Step | Day (Seq 1 / Seq 2) | Threading Mode | Angle & Value Hook | Word Target | Footer Included? |
| :---: | :---: | :---: | :--- | :---: | :---: |
| **Step 1** | Day 1 / Day 1 | `new_thread` | **Operational Pain + Demo Video Offer:** Calls out squad WhatsApp chaos, attendance roll-calls & monthly fee collection tailored to `Football`, `Padel` (+ Padel Connect), or `Cricket` (+ Crictier/Vector Vision). CTA: *"Reply 'yes' for a 2-minute demo video."* | `65–115` words | Yes (`QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.`) |
| **Step 2** | Day 3 / Day 4 | `reply_to_thread` | **Concrete Before/After Workflow Bump:** Replies in Thread 1 showing automated pre-session parent RSVP -> tap check-in -> live `Paid / Due / Overdue` fee status. | `45–95` words | Clean sign-off (`Sales Vector Team`) |
| **Step 3** | Day 7 / Day 8 | `new_thread` | **Transparent Pricing + Subsidy Program:** Opens Thread 2 quoting **`$300/month` or `$2,000/year`** upfront + **[Vector Academy Subsidy Program](https://academy.sportsvector.co/subsidy-program)** link (+ regional Arabic/Spanish/French P.S. where applicable). | `65–115` words | Yes |
| **Step 4** | Day 11 / Day 12 | `reply_to_thread` | **Zero-Migration Proof + QSTP/Aspire Credibility:** Replies in Thread 2 addressing switching friction (24-hour Excel/WhatsApp roster import) + backing from QSTP, Aspire Zone, QCA & PSL. | `45–95` words | Clean sign-off |
| **Step 5** | Day 16 / Day 17 | `new_thread` | **Parent Retention & Player Progress Cards:** Opens Thread 3 highlighting longitudinal athlete metrics (attendance streaks, skill progress, coach notes) that keep parents renewing every term. | `65–115` words | Yes |
| **Step 6** | Day 21 / Day 22 | `reply_to_thread` | **Polite 3-Sentence Breakup & Referral Check:** Replies in Thread 3 closing the loop respectfully and asking who oversees academy operations if someone else handles it. | `40–85` words | Clean sign-off |

### Inbound Reply Handling SOP
1. **Prospect Replies *"Yes"* / *"Send demo"* / Asks for Info:**
   - Pause contact in Apollo (`finished_replied`) and reply from `sales@sportsvector.co` with the **[Vector Academy Demo Videos Google Drive Folder](https://drive.google.com/drive/folders/1YKjonTeJnu6b2FtJ6VqELzwCtr0ule5i?usp=drive_link)** + optional 15-minute walkthrough offer.
2. **Prospect Redirects to Another Decision-Maker / OOO Referral:**
   - Mark original contact `finished_replied`, run the referred email through `multi_layer_verifier.py`, and enroll the verified decision-maker.
3. **Prospect Replies *"Stop"* / *"Unsubscribe"* / *"Not interested"*:**
   - Immediately mark contact `finished_replied` / `do_not_contact` in Apollo and log in `03_replied_and_do_not_auto_enroll.csv` + the Outreach Responses Dossier.

---

## 6. Exhaustive Catalog of All 21 Python Pipelines (`pipelines/`)

Every script is parameterized and safe to run from the repository root (`cd sportsvector`).

### 6.1 Configuration & Workspace Onboarding (`pipelines/config/`)
| Script | Purpose | Example Command |
| :--- | :--- | :--- |
| [`pipelines/config/settings.py`](./pipelines/config/settings.py) | Auto-loads `.env` & `.mcp.json`, exposes directory paths (`DATA_DIR`, `CACHE_DIR`, `VERIFIED_BATCHES_DIR`), service URLs, and the 16-column Master Sheet schema. | Imported automatically by all pipelines |
| [`pipelines/config/setup_workspace.py`](./pipelines/config/setup_workspace.py) | Cross-platform teammate onboarding script: creates `.env`, generates `.mcp.json` & Antigravity `mcp_config.json`, runs linter self-tests, and checks Composio status. | `python pipelines/config/setup_workspace.py --composio-key "<KEY>"` |

### 6.2 Scraping & Multi-Region Discovery (`pipelines/scraping/`)
| Script | Purpose | Example Command |
| :--- | :--- | :--- |
| [`pipelines/scraping/academy_maps_scraper.py`](./pipelines/scraping/academy_maps_scraper.py) | Parameterized multi-region (`qatar`, `uae`, `ksa`, `uk`, `australia`, etc.) & multi-sport (`football`, `cricket`, `padel`, `basketball`) orchestrator over `:8080`. | `python pipelines/scraping/academy_maps_scraper.py --region qatar --sport padel --depth 5 --socials` |
| [`pipelines/scraping/run_gmaps_gcc_cricket_padel_wave.py`](./pipelines/scraping/run_gmaps_gcc_cricket_padel_wave.py) | High-yield Google Maps wave across Doha, Riyadh, Jeddah, Dubai, UK & Australia with automatic 7-subpage crawl, 6-layer verification & Master Sheet append. | `python pipelines/scraping/run_gmaps_gcc_cricket_padel_wave.py` |
| [`pipelines/scraping/fresh_mena_cricket_padel_discovery.py`](./pipelines/scraping/fresh_mena_cricket_padel_discovery.py) | Multi-engine SERP discovery (`OpenSERP` / DuckDuckGo / Bing) targeting GCC, Cricket, and Padel commercial academies not yet in Google Maps dumps. | `python pipelines/scraping/fresh_mena_cricket_padel_discovery.py` |

### 6.3 Zero-Credit Enrichment & Lead Unlocking (`pipelines/enrichment/`)
| Script | Purpose | Example Command |
| :--- | :--- | :--- |
| [`pipelines/enrichment/academy_enricher.py`](./pipelines/enrichment/academy_enricher.py) | Core zero-credit website crawler + OpenSERP LinkedIn X-Ray extractor for Decision-Maker Name/Title, Sport Vertical, Squads, and Custom Pain Opener. | `python pipelines/enrichment/academy_enricher.py --input data/raw_maps/sample.csv --output data/enriched/out.csv` |
| [`pipelines/enrichment/upgrade_generic_emails.py`](./pipelines/enrichment/upgrade_generic_emails.py) | Scans verified academies using `info@`/`contact@` across 7 subpages + M365 `GetCredentialType` to upgrade them to personal founder/director emails. | `python pipelines/enrichment/upgrade_generic_emails.py` |
| [`pipelines/enrichment/unlock_held_and_tab4_leads.py`](./pipelines/enrichment/unlock_held_and_tab4_leads.py) | Deep website-attestation & alternate-inbox recovery pass on held corporate leads and curated Tab 4 (`High-Fit Needs Email Enrichment`) clubs. | `python pipelines/enrichment/unlock_held_and_tab4_leads.py` |
| [`pipelines/enrichment/run_mena_wave1_enrichment.py`](./pipelines/enrichment/run_mena_wave1_enrichment.py) | Regional enrichment + verification runner for MENA/GCC academy cohorts (UAE, Qatar, Bahrain, Saudi Arabia, Kuwait). | `python pipelines/enrichment/run_mena_wave1_enrichment.py` |
| [`pipelines/enrichment/run_global_wave_enrichment.py`](./pipelines/enrichment/run_global_wave_enrichment.py) | Global enrichment + verification runner across all 17 legacy regional/sport cohorts into Brand-New verified leads. | `python pipelines/enrichment/run_global_wave_enrichment.py` |
| [`pipelines/enrichment/run_tab2_followup_verification.py`](./pipelines/enrichment/run_tab2_followup_verification.py) | Verifies corporate leads from the `Contacted 1x (Follow-Up Queue)` cohort while preserving exact historical first-touch dates. | `python pipelines/enrichment/run_tab2_followup_verification.py` |

### 6.4 6-Layer Email Verification (`pipelines/verification/`)
| Script | Purpose | Example Command |
| :--- | :--- | :--- |
| [`pipelines/verification/multi_layer_verifier.py`](./pipelines/verification/multi_layer_verifier.py) | Full 6-Layer Email Verification Waterfall (Syntax/DoH MX/Gateway -> M365 `GetCredentialType` -> Reacher -> Truemail -> Go Verifier -> BounceBan + Free-Mode Live-Website Attestation). | `python pipelines/verification/multi_layer_verifier.py --email director@academy.com --website https://academy.com --free-mode` |

### 6.5 Anti-Slop Copy Engine & Linter (`pipelines/copy_engine/`)
| Script | Purpose | Example Command |
| :--- | :--- | :--- |
| [`pipelines/copy_engine/humanizer_and_emb_linter.py`](./pipelines/copy_engine/humanizer_and_emb_linter.py) | Deterministic Slot Sanitizer + 26-Pattern `humanizer` & `email-marketing-bible` linter enforcing word limits, punctuation hygiene, thread-prefix rules, and footer compliance. | `python pipelines/copy_engine/humanizer_and_emb_linter.py --self-test` |

### 6.6 Apollo Sequence Generation, Prioritization & Live Sync (`pipelines/apollo_sync/`)
| Script | Purpose | Example Command |
| :--- | :--- | :--- |
| [`pipelines/apollo_sync/generate_sequence_payloads.py`](./pipelines/apollo_sync/generate_sequence_payloads.py) | Generates all `7,932` humanized 6-step emails (`1,322` leads × `6` steps), runs `--lint-strict`, writes `presend_audit_packet.md`, exports sport CSVs, and syncs Master Google Sheet tabs. | `python pipelines/apollo_sync/generate_sequence_payloads.py --lint-strict` |
| [`pipelines/apollo_sync/sync_rewritten_6step_sequences.py`](./pipelines/apollo_sync/sync_rewritten_6step_sequences.py) | Updates `Step_1..Step_6` custom fields on all `968` active commercial contacts in live Apollo in priority order with hourly/24h rate-limit checkpointing (`rewrite_6step_sync_checkpoint.json`). | `python pipelines/apollo_sync/sync_rewritten_6step_sequences.py --batch-limit 200` |
| [`pipelines/apollo_sync/enroll_apollo_wave.py`](./pipelines/apollo_sync/enroll_apollo_wave.py) | Bulk-creates `Safe To Send == TRUE` contacts in Apollo (`run_dedupe=True`) with all 15 `typed_custom_fields` and enrolls waves into Seq 1 & Seq 2 from `sales@sportsvector.co`. | `python pipelines/apollo_sync/enroll_apollo_wave.py --seq1-enroll-limit 50 --seq2-enroll-limit 50` |
| [`pipelines/apollo_sync/prioritize_commercial_academies.py`](./pipelines/apollo_sync/prioritize_commercial_academies.py) | Audits enrolled contacts to pause non-commercial grassroots volunteer clubs and prioritize commercial academies (MENA, Padel, Cricket, Named Directors). | `python pipelines/apollo_sync/prioritize_commercial_academies.py --dry-run` |
| [`pipelines/apollo_sync/prepare_apollo_batch.py`](./pipelines/apollo_sync/prepare_apollo_batch.py) | Filters enriched CSVs down to `100%` `Safe To Send == TRUE` rows, validates clean corporate domains, and formats Apollo-ready enrollment batches. | `python pipelines/apollo_sync/prepare_apollo_batch.py --help` |
| [`pipelines/apollo_sync/deduplicate_legacy_outreach.py`](./pipelines/apollo_sync/deduplicate_legacy_outreach.py) | Cross-references read-only legacy sheets against historical `Widad Crictier ReachOut` logs to partition leads into Brand-New, Contacted-1x, Replied, and High-Fit queues. | `python pipelines/apollo_sync/deduplicate_legacy_outreach.py` |

### 6.7 Composio Workspace & Executive Reporting (`pipelines/composio_sync/`)
| Script | Purpose | Example Command |
| :--- | :--- | :--- |
| [`pipelines/composio_sync/workspace_manager.py`](./pipelines/composio_sync/workspace_manager.py) | Repo-scoped Composio MCP client: inspects toolkit connection health (`--status`) and generates OAuth onboarding links (`--connect`) for Gmail, Sheets, Docs, Calendar & Calendly. | `python pipelines/composio_sync/workspace_manager.py --status` |
| [`pipelines/composio_sync/export_outreach_responses_doc.py`](./pipelines/composio_sync/export_outreach_responses_doc.py) | Builds & updates the formatted **Outreach Responses** Google Doc (`1XEqjEOtco_J5ooDSpxz9iXRTwq16kWbaf2SMkP3un5I`) and local Word file (`Vector_Academy_Outreach_Responses.docx`). | `python pipelines/composio_sync/export_outreach_responses_doc.py` |

---

## 7. Vendored `Services/` Stack & Docker Operations

All 7 external tools live directly inside [`Services/`](./Services/) and are orchestrated via [`Services/docker-compose.yml`](./Services/docker-compose.yml):

| Service Folder | Role | Local Port | Startup Profile |
| :--- | :--- | :---: | :--- |
| `Services/google-maps-scraper-kit/` | `gosom/google-maps-scraper` web UI/API + zero-dependency `scripts/scrape.py` CLI | `http://localhost:8080` | Default (`google-maps-scraper`) |
| `Services/openserp/` | Multi-engine Google / Bing / DuckDuckGo SERP API (`karust/openserp`) | `http://localhost:7000` | Default (`openserp`) |
| `Services/reacher/` | Layer 3 Rust deep SMTP, catch-all & disposable verifier (`reacherhq`) | `http://localhost:8081` | `--profile verifiers` |
| `Services/truemail/` | Layer 4 Ruby email validator (`truemail-rb/truemail`) | `http://localhost:8082` | Reference / Wrapper |
| `Services/email-verifier/` | Layer 5 Go email syntax, DNS/MX & SMTP verifier (`umuterturk/email-verifier`) | `http://localhost:8083` | Reference / Wrapper |
| `Services/humanizer/` | Vendored `blader/humanizer` (`v4.0.0`) 26-pattern AI-writing tell remover | Local Skill + Validator | Always available (no Docker needed) |
| `Services/email-marketing-bible/` | Vendored `CosmoBlk/email-marketing-bible` (`v2.8.4`) cold email & ESP safety bible | Local Skill + References | Always available (no Docker needed) |

```bash
# Start Google Maps Scraper (:8080) and OpenSERP (:7000)
docker compose -f Services/docker-compose.yml up -d google-maps-scraper openserp

# Start full stack including Reacher Rust SMTP Verifier (:8081)
docker compose -f Services/docker-compose.yml --profile verifiers up -d

# Verify running containers
curl -s http://localhost:8080/api/v1/jobs
curl -s "http://localhost:7000/mega/search?text=Doha+football+academy&lang=EN"
```

---

## 8. Bundled AI Agent Skills & Repo-Scoped MCP Isolation (`.agents/`)

Opening this repository in **Google Antigravity**, **Claude Code**, or **Cursor** automatically loads:

1. **Repo-Scoped MCP Plugin (`.agents/plugins/vector-academy-mcp/` & `.mcp.json`):**
   - **`composio`** (`https://connect.composio.dev/mcp` authenticated via `.env` `VECTOR_ACADEMY_COMPOSIO_KEY`) — isolated to `sales@sportsvector.co` (`gmail`, `googlesheets`, `googledocs`, `googlecalendar`, `googledrive`, `apollo`).
   - **`apollo-vector-academy`** (`https://mcp.apollo.io/mcp`) — namespaced specifically as `apollo-vector-academy` (`ServerName: "vector-academy-mcp_apollo-vector-academy"`) so its OAuth token never collides with global `"apollo"` servers from other businesses.
2. **Four Repo-Local Skills (`.agents/skills/`):**
   - **[`humanizer`](./.agents/skills/humanizer/SKILL.md):** Strips 26 AI-writing tells whenever drafting 1-on-1 prospect replies, follow-ups, or sequence copy.
   - **[`email-marketing-bible`](./.agents/skills/email-marketing-bible/SKILL.md):** Enforces cold-email architecture, subject-line rules, deliverability gates, and pre-send audits.
   - **[`google-maps-scraper`](./.agents/skills/google-maps-scraper/SKILL.md):** Teaches the agent how to run regional sports academy scrapes against `:8080` and log outputs cleanly under `data/raw_maps/`.
   - **[`outreach-system-architect`](./.agents/skills/outreach-system-architect/SKILL.md):** Packages this entire 4-Tier Vector Academy architecture into a 6-stage interactive wizard + CLI bootstrapper (`scripts/bootstrap_outreach_repo.py`) so your team can spin up an identical, isolated outreach repository for any future Sports Vector product (e.g., *Crictier*, *Vector Vision*, *Padel Connect*).

---

## 9. Cross-Session Memory, Registries & Locked ADRs (`ADR-001`–`ADR-010`)

Every AI or human session follows the **Boot -> Execute -> Shutdown** lifecycle defined in [`AGENTS.md`](./AGENTS.md):
- **On Session Start:** Read [`memory/CURRENT_STATE.md`](./memory/CURRENT_STATE.md), [`memory/DECISIONS.md`](./memory/DECISIONS.md), [`memory/OUTREACH_LEDGER.md`](./memory/OUTREACH_LEDGER.md), and [`registries/*.md`](./registries/).
- **Before Session End:** Update `CURRENT_STATE.md`, append any batch/reply changes to `OUTREACH_LEDGER.md`, update `registries/*.md` if any resource IDs changed, and write a session log in `memory/sessions/YYYY-MM-DD-session-NNN.md`.

### Summary of Locked Architecture Decisions ([`memory/DECISIONS.md`](./memory/DECISIONS.md))
| ADR | Locked Rule |
| :---: | :--- |
| **`ADR-001`** | We sell **Vector Academy** (`academy.sportsvector.co`), backed by parent company **Sports Vector** (`sportsvector.co`). |
| **`ADR-002`** | Strict **4-Tier Repository Topology** and **Zero Root Sprawl** (no ad-hoc CSVs, HTML dumps, or `apply_batch_N.py` scripts at root). |
| **`ADR-003`** | Strict **Repo-Scoped MCP Isolation** (`VECTOR_ACADEMY_COMPOSIO_KEY` + `apollo-vector-academy`); never touch global MCP configs. |
| **`ADR-004`** | Mandatory **6-Layer Email Verification Gate** (`Safe To Send == TRUE`) maintaining `< 2.0%` bounce rate (target `0.0%`). |
| **`ADR-005`** | **Zero-Credit Decision-Maker Enrichment** first—never burn paid Apollo enrichment credits without explicit approval. |
| **`ADR-006`** | All mailboxes, Sheets, Docs, links, and sequences are tracked in **`registries/*.md`** rather than hardcoded across scripts. |
| **`ADR-007`** | **100% Read-Only Protection** on legacy files (`Cricket Leadgen (Widad)`, `sydney_verified_clubs`, `bahrain_verified_clubs`, `Widad Crictier ReachOut`); all writes go strictly to Master Sheet `1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw` and new Vector Academy Docs. |
| **`ADR-008`** | Exclusive sender **`sales@sportsvector.co`**, unified pricing (**`$300/mo` or `$2,000/yr`** + Subsidy Program), and Demo Videos Drive link (`1YKjonTeJnu6b2FtJ6VqELzwCtr0ule5i`) on positive replies. |
| **`ADR-009`** | Mailbox send cap on `sales@sportsvector.co` (`6b0175ccab5430002047ffec`) set to **`90/day`**, **`12/hour`**, **`300s` minimum spacing**. |
| **`ADR-010`** | Both Apollo sequences run **6 Steps (`3-Thread × 2-Touch`)** signed by **`Sales Vector Team`**, and 100% of copy must pass `humanizer_and_emb_linter.py` (`0` violations) before sync. |

---

## 10. Day-to-Day Playbooks ("How Do I Do X?")

### A. Check New Sequence Replies, Bounces & Update the Google Doc Dossier
Ask your AI agent: *"Check any new replies and sequence status"* — or run:
```bash
# Re-export the Google Doc (1XEqjEOtco_J5ooDSpxz9iXRTwq16kWbaf2SMkP3un5I) + local .docx after adding/updating replies
python pipelines/composio_sync/export_outreach_responses_doc.py
```

### B. Resume Syncing Remaining Rewritten 6-Step Contacts to Live Apollo
`sync_rewritten_6step_sequences.py` automatically reads `data/cache/rewrite_6step_sync_checkpoint.json` and updates the next `200` contacts per Apollo hourly API window (`600/24h` max):
```bash
# Preview remaining contacts in priority order
python pipelines/apollo_sync/sync_rewritten_6step_sequences.py --dry-run

# Push the next 200 contacts in this hourly API window
python pipelines/apollo_sync/sync_rewritten_6step_sequences.py --batch-limit 200
```

### C. Scrape, Enrich, Verify & Enroll a Brand-New City or Sport Vertical
```bash
# 1. Start local Google Maps Scraper (:8080) & OpenSERP (:7000)
docker compose -f Services/docker-compose.yml up -d google-maps-scraper openserp

# 2. Scrape academies in target region & sport (saved to data/raw_maps/)
python pipelines/scraping/academy_maps_scraper.py --region uae --sport padel --depth 5 --socials

# 3. Enrich decision-makers & pain openers (zero Apollo credits)
python pipelines/enrichment/academy_enricher.py \
  --input data/raw_maps/<scraped_file>.csv \
  --output data/enriched/new_wave_enriched.csv

# 4. Verify single or batch emails through the 6-Layer Waterfall
python pipelines/verification/multi_layer_verifier.py \
  --email founder@examplepadel.ae \
  --website https://examplepadel.ae \
  --free-mode

# 5. Regenerate & strict-lint 6-step humanized payloads + sync Master Sheet
python pipelines/apollo_sync/generate_sequence_payloads.py --lint-strict

# 6. Enroll newly verified Safe-To-Send contacts into Apollo Sequence 1
python pipelines/apollo_sync/enroll_apollo_wave.py --seq1-enroll-limit 50 --seq2-enroll-limit 0
```

### D. Edit Sequence Copy & Guarantee Zero AI-Tells / Deliverability Regressions
1. Edit templates in [`pipelines/apollo_sync/generate_sequence_payloads.py`](./pipelines/apollo_sync/generate_sequence_payloads.py).
2. Run strict validation across all `7,932` rendered emails:
   ```bash
   python pipelines/copy_engine/humanizer_and_emb_linter.py --self-test
   python pipelines/apollo_sync/generate_sequence_payloads.py --lint-strict
   ```
3. Inspect [`data/verified_batches/presend_audit_packet.md`](./data/verified_batches/presend_audit_packet.md), then push updated fields via `sync_rewritten_6step_sequences.py`.
