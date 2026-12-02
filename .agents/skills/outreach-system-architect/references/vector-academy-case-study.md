# Vector Academy (`sportsvector`) — Gold-Standard Case Study & Reference Architecture

> **Reference Document:** This file documents the exact architecture, decisions, services, MCP isolation strategy, and file topology built for **Vector Academy** (`<repo-root>`). Use this as the canonical baseline whenever bootstrapping a new project with `outreach-system-architect`.

---

## 1. Background: The Problem We Solved
When working on `RingAssist`, we built powerful outreach components (Google Maps scraping, website decision-maker enrichment, BounceBan + Free-Mode verification, Apollo sequence management, and Composio Gmail/Sheets sync). However:
- **180+ files** (`apply_hotels_batch10..24.py`, `apply_restaurants_batch7..43.py`, dozens of raw CSVs and screenshots) were scattered across the workspace root and `apps/`.
- **No Cross-Session Memory Layer existed:** Every time a new chat session started, the user had to re-explain the product, the connected mailboxes, the spreadsheet IDs, and what batches had already been processed.
- **No Repo-Scoped MCP Isolation existed:** Connecting a new Apollo or Composio account risked colliding with `widad@ring-assist.net`.

For **Vector Academy** (`https://academy.sportsvector.co/`), built by parent company **Sports Vector** (`https://sportsvector.co/`), we engineered the **4-Tier Spec-Driven + Cross-Session Memory + Multi-Resource Registry + Services Architecture**.

---

## 2. Complete 4-Tier Repository Topology Built for Vector Academy

```text
<repo-root>/
├── AGENTS.md                        # Tier 1: Master Operational Constitution & Embedded PROFILE.md
├── CLAUDE.md                        # Tier 1: Pointer file instructing Claude to read AGENTS.md for everything
├── PROFILE.md                       # Tier 1: Canonical Target Product & Parent Company Dossier
├── ARCHITECTURE.md                  # Tier 1: End-to-End Technical Blueprint & Pipeline Manual
├── .mcp.json                        # Tier 3: Repo-scoped MCP config (Composio key + apollo-<project-slug>)
├── .gitignore                       # Prevents committing raw CSV dumps, caches, and temp files
│
├── .agents/                         # Tier 3: Repo-Scoped Antigravity Customizations
│   ├── plugins.json                 # Registers .agents/plugins
│   ├── skills.json                  # Registers .agents/skills
│   ├── plugins/
│   │   └── <project-slug>-mcp/
│   │       ├── plugin.json          # Plugin manifest scoped strictly to this repository
│   │       └── mcp_config.json      # Repo-scoped Composio + apollo-<project-slug> MCP definitions
│   └── skills/
│       ├── google-maps-scraper/
│       │   └── SKILL.md             # Local skill pointing to Services/google-maps-scraper-kit
│       └── outreach-system-architect/
│           └── SKILL.md             # Reference copy of this architectural skill
│
├── memory/                          # Tier 2: Cross-Session Memory & Audit Ledger
│   ├── CURRENT_STATE.md             # Live snapshot of infrastructure, queues & next actions
│   ├── DECISIONS.md                 # Immutable Architecture Decision Records (ADR-001..006)
│   ├── OUTREACH_LEDGER.md           # Chronological ledger of all batches, verifications & enrollments
│   └── sessions/                    # Per-session markdown logs
│       └── YYYY-MM-DD-session-001.md
│
├── specs/                           # Tier 2: Spec-Driven Pipeline Contracts
│   ├── 01-scraping-and-discovery.md
│   ├── 02-email-verification-stack.md
│   ├── 03-enrichment-and-personalization.md
│   ├── 04-apollo-sequence-operations.md
│   └── 05-composio-workspace-sync.md
│
├── registries/                      # Tier 3: Multi-Resource Registries (Synced via MCP)
│   ├── mailboxes.md                 # All connected sender mailboxes (Apollo + Composio Gmail IDs)
│   ├── sheets-and-docs.md           # All Google Sheets, Tab GIDs, 16-Col Schema, Google Docs & Word Docs
│   ├── calendly-and-links.md        # All Calendly booking URLs, product demo links & conversion CTAs
│   └── apollo-sequences.md          # All Apollo Sequences, IDs, 6-step templates & daily caps
│
├── Services/                        # Tier 4A: External Cloned Repositories & Unified Docker Stack
│   ├── docker-compose.yml           # Unified Docker Compose (:8080, :7000, :8081, :8082, :8083)
│   ├── README.md                    # Service port map, startup commands & health checks
│   ├── google-maps-scraper-kit/     # Port 8080: Local Dockerized Google Maps Scraper + scripts/scrape.py
│   ├── openserp/                    # Port 7000: Cloned karust/openserp multi-engine SERP API
│   ├── reacher/                     # Port 8081: Cloned reacherhq/check-if-email-exists Rust verifier
│   ├── truemail/                    # Port 8082: Cloned truemail-rb/truemail Ruby email validator
│   └── email-verifier/              # Port 8083: Cloned umuterturk/email-verifier Go verifier
│
├── pipelines/                       # Tier 4B: Modular, Parameterized Execution Scripts
│   ├── config/
│   │   └── settings.py              # Reads .mcp.json, service endpoints, and 16-column schema constants
│   ├── scraping/
│   │   └── academy_maps_scraper.py  # Multi-region, multi-vertical Google Maps scraping orchestrator
│   ├── enrichment/
│   │   └── academy_enricher.py      # Zero-credit decision-maker discovery & custom pain opener generator
│   ├── verification/
│   │   └── multi_layer_verifier.py  # 6-Layer Email Verification Waterfall + M365 Enum + BounceBan + Free Mode
│   ├── apollo_sync/
│   │   └── prepare_apollo_batch.py  # Prepares 100% verified safe_to_send batches for Apollo enrollment
│   └── composio_sync/
│       └── workspace_manager.py     # Repo-scoped Composio MCP client (Gmail, Sheets, Docs, Calendar, Calendly)
│
└── data/                            # Local working data store (structured, never dumped at root)
    ├── cache/                       # Permanent verification & domain caches (bounceban_cache.json, mx_gateway_cache.json)
    ├── raw_maps/                    # Raw CSV outputs from Services/google-maps-scraper-kit
    ├── enriched/                    # Enriched leads with decision-makers & custom pain openers
    └── verified_batches/            # Final 100% verified Apollo-ready enrollment CSVs
```

---

## 3. The 6 Foundational Architecture Decision Records (ADRs)

Every project bootstrapped by `outreach-system-architect` locks these 6 baseline ADRs in `memory/DECISIONS.md`:

1. **ADR-001 (Target Product vs. Parent Company Positioning):** Clearly separates the primary B2B product being sold (e.g., *Vector Academy* at `academy.sportsvector.co`) from the parent company (*Sports Vector* at `sportsvector.co`), leveraging the parent company for institutional authority and ecosystem cross-sells.
2. **ADR-002 (4-Tier Repository Topology & Zero Root File Sprawl):** Bans ad-hoc `.py`, `.csv`, `.json`, `.html`, and `.png` files in the root directory and bans numbered batch scripts (`apply_batch1..43.py`). All scripts in `pipelines/` must be parameterized CLI tools.
3. **ADR-003 (Strict Repo-Scoped MCP Isolation):** Scopes the project's Composio API key (`x-consumer-api-key`) and namespaced Apollo MCP server (`apollo-<project-slug>`) strictly to `.mcp.json` and `.agents/plugins/<project-slug>-mcp/mcp_config.json`. Never touches `~/.gemini/config/` or other repositories.
4. **ADR-004 (6-Layer Email Verification Gate — `<2%` Bounce Ceiling, `0%` Target):** Prohibits enrolling any contact into Apollo unless `safe_to_send == True` from the 6-Layer Waterfall:
   - Layer 1: Syntax, Role-Trap Filter, Google DoH MX, SPF/DMARC & Gateway Fingerprinting (`m365`, `google_workspace`, `mimecast`, `proofpoint`, `barracuda`, `mailinblack`, `zoho`, `custom_smtp`).
   - Layer 2: Microsoft 365 Managed Tenant & Non-Bouncing User Enumeration (`GetCredentialType` -> `IfExistsResult == 0` confirms active user; `IfExistsResult == 1` immediately rejects non-existent mailbox).
   - Layer 3: Reacher (`Services/reacher` at `http://localhost:8081`).
   - Layer 4: Truemail (`Services/truemail` at `http://localhost:8082`).
   - Layer 5: Go Email Verifier (`Services/email-verifier` at `http://localhost:8083`).
   - Layer 6: BounceBan Waterfall API + Automatic Zero-Cost Live-Website Attestation Fallback.
5. **ADR-005 (Zero-Credit Decision-Maker Enrichment & Pain-Point Personalization):** Crawls target websites (`/`, `/about`, `/team`, `/contact`, `/impressum`) + queries OpenSERP (`:7000`) for LinkedIn decision-makers, never fabricates `<first-word>.com` domains, and generates custom operational pain-point openers.
6. **ADR-006 (Modular Multi-Resource Registries in `registries/`):** Tracks all sender mailboxes, Google Sheets/Docs, Calendly links, and Apollo sequences in `registries/*.md` synced with live MCP account IDs.
