---
name: outreach-system-architect
description: >-
  Architects and bootstraps a complete 4-Tier Spec-Driven B2B Outreach, Cross-Session
  Memory, Multi-Resource Registry, Repo-Scoped MCP (Composio + Apollo), and Local
  Docker Services System (Google Maps Scraper, OpenSERP, 6-Layer Email Verification
  Waterfall, Zero-Credit Decision-Maker & AI Personalization Engine) modeled on the
  Vector Academy (sportsvector) gold-standard architecture. Always begins with a
  mandatory 6-stage interactive interview to gather company/product URLs, ICP,
  services/MCPs to include or exclude, and API keys before auto-researching the
  product and scaffolding the repository.
---

# Outreach System Architect (`outreach-system-architect`)

## Overview

The **Outreach System Architect** skill packages the complete 4-Tier Spec-Driven, Cross-Session Memory, Multi-Resource Registry, Repo-Scoped MCP Isolation, and Multi-Service Outreach Architecture created for **Vector Academy** (`<repo-root>`) into a repeatable, zero-amnesia onboarding and scaffolding system for any new company or product.

### Why This Architecture Exists
In legacy projects (such as `RingAssist`), ad-hoc outreach work caused:
1. **Severe Root File Sprawl:** 180+ scattered one-off scripts (`apply_batch1..43.py`), dozens of root CSV files, and unindexed screenshots.
2. **Cross-Session Amnesia:** Every new AI session started with zero knowledge of what product was being sold, which mailboxes or Google Sheets were active, what emails had already been verified, or what decisions were made in earlier sessions.
3. **Global MCP Collisions:** Updating a Composio API key or Apollo OAuth session in one project accidentally overwrote the credentials for other projects on the same machine.

This skill eliminates all three failure modes permanently by enforcing a **Mandatory 6-Stage Discovery Interview**, **Live Product & Parent Company Web Research**, **Strict Repo-Scoped MCP Isolation**, and a **4-Tier Repository Topology**.

---

## Dependencies

This skill integrates with and references the following installed skills:
- **`google-maps-scraper`:** Installed locally into `<new-repo>/.agents/skills/google-maps-scraper/SKILL.md` and bound to `<new-repo>/Services/google-maps-scraper-kit` (`http://localhost:8080`) for multi-region local business and entity scraping.
- **`agy-customizations`:** Used to configure workspace-scoped plugins (`.agents/plugins/<project-slug>-mcp/plugin.json` and `mcp_config.json`), `.agents/plugins.json`, `.agents/skills.json`, and hierarchical `AGENTS.md` / `CLAUDE.md` rules.

---

## Quick Start

When the user invokes `outreach-system-architect` (or asks to set up the outreach, memory, and MCP architecture for a new company/project):

1. **DO NOT immediately generate files or guess the stack.**
2. **Run Phase 1 (Mandatory 6-Stage Interactive Discovery Interview)** using the `ask_question` tool one stage at a time.
3. **Run Phase 2 (Automated Website & Ecosystem Deep-Dive)** on the URLs provided by the user.
4. **Run Phase 3 (Automated 4-Tier Scaffolding & Service Provisioning)** using `uv run python scripts/bootstrap_outreach_repo.py` and the blueprints in `references/`.
5. **Run Phase 4 (Repo-Scoped MCP OAuth Handshake & Registry Locking)** to authenticate Composio and Apollo in total isolation and record the live Account IDs in `registries/*.md`.
6. **Run Phase 5 (End-to-End Verification Self-Test)** to confirm all 4 tiers, verification layers, and registries pass with zero errors.

---

## Phase 1: Mandatory 6-Stage Interactive Discovery Interview

> [!CAUTION]
> **NEVER SKIP THIS INTERVIEW.** You must walk down each branch of the design tree one stage at a time using `ask_question` (or direct questions when collecting free-text URLs and API keys). Always provide your recommended default based on the **Vector Academy (`sportsvector`) Gold-Standard Baseline**, and explicitly ask what should be kept, customized, added, or removed.

### Stage 1: Company, Parent Entity & Product URLs
Ask the user for the core identity of the business:
1. **Target Product / Service Being Sold:** What is the exact name and website URL of the product we are selling in our outreach? (e.g., in Vector Academy: **Vector Academy** at `https://academy.sportsvector.co/`).
2. **Parent Company / Authority Entity (Optional):** Is there a parent company or broader ecosystem website that provides credibility, backing, or sibling products? (e.g., **Sports Vector** at `https://sportsvector.co/`).
3. **Primary Outreach Domain & Sender Email:** What is the primary corporate domain and sender email address? (e.g., `sales@sportsvector.co` / `info@sportsvector.co`).

*(Immediately after Stage 1, fetch and analyze the provided URLs using `search_web` and `curl.exe -sL` into a temporary scratch file—never leave `.html` files in the repo root! Present a concise summary of the product's core pillars, value propositions, and parent company credibility to confirm understanding before moving to Stage 2.)*

### Stage 2: ICP, Target Verticals, Geographies & Personalization Angles
Ask the user to confirm or customize:
1. **Target Verticals / Business Categories:** What specific businesses or organizations are we scraping and targeting?
   - *Vector Academy example:* Youth & Commercial Sports Academies (Football, Cricket, Padel, Basketball, Tennis, Swimming, Multi-Sport).
   - *RingAssist example:* Hotels, Resorts, Restaurants, Fine Dining, Medical/Dental Clinics.
2. **Target Geographies:** Which regions/cities are Priority Tier 1, Tier 2, and Tier 3? (e.g., MENA/GCC, UK/Europe, Australia/Oceania, North America, South Asia).
3. **Target Decision-Maker Titles:** Which roles are the economic buyers and operational champions? (e.g., `Founder`, `Owner`, `Managing Director`, `CEO`, `Academy Director`, `Technical Director`, `General Manager`, `Head Coach`).
4. **Custom Zero-Credit Personalization Angles:** What specific data points should `pipelines/enrichment/` extract from each target's website or Google Maps profile to generate the tailored `Custom Pain Opener`?
   - *Vector Academy example:* Extracts `Sport Vertical`, `Age Groups / Squads` (`U-8 to U-18`), and `Admin Friction Signals` (WhatsApp links, Google Forms, manual PDF registration) -> generates an opener about replacing scattered WhatsApp groups and manual fee/attendance tracking with one connected operating system + Subsidy Program hook.

### Stage 3: `Services/` Stack Selection (Keep, Add, or Remove)
Present the **Vector Academy Default `Services/` Stack** and ask the user whether to keep all 7 layers, remove any service, or add new ones:

| Service / Layer | Default Repo / Engine in `Services/` | Local Port | Purpose | Keep / Remove / Customize? |
| :--- | :--- | :---: | :--- | :--- |
| **1. Google Maps Scraper** | `Services/google-maps-scraper-kit` (`gosom/google-maps-scraper` + `scripts/scrape.py`) | `:8080` | Multi-region & keyword scraping (Name, Address, Phone, Website, Direct Emails, Rating, Reviews, Categories, `--socials`) | Default: **Keep** (copy from `Services/google-maps-scraper-kit`) |
| **2. OpenSERP Search Engine** | `Services/openserp` (`https://github.com/karust/openserp.git`) | `:7000` | Multi-engine SERP (Google/Bing/DuckDuckGo) for LinkedIn X-Ray (`site:linkedin.com/in/`) & website discovery + Antigravity `search_web` | Default: **Keep** |
| **3. Layer 1 & 2 DNS/Gateway + M365 Enumeration** | Built into `pipelines/verification/multi_layer_verifier.py` | Native HTTPS | Google DoH MX/SPF/DMARC, Gateway Fingerprinting (`M365`, `Google Workspace`, `Mimecast`, `Proofpoint`, `Barracuda`) + M365 `GetCredentialType` (`IfExistsResult == 0` user check) | Default: **Keep (Mandatory)** |
| **4. Layer 3 — Reacher** | `Services/reacher` (`https://github.com/reacherhq/check-if-email-exists.git`) | `:8081` | Rust deep SMTP, catch-all, disposable, role-account & inbox reachability verifier | Default: **Keep** |
| **5. Layer 4 — Truemail** | `Services/truemail` (`https://github.com/truemail-rb/truemail.git`) | `:8082` | Ruby configurable email validator (Regex, MX, MX-blacklist, SMTP `RCPT TO`) | Default: **Keep** |
| **6. Layer 5 — Go Email Verifier** | `Services/email-verifier` (`https://github.com/umuterturk/email-verifier.git`) | `:8083` | Go syntax, DNS/MX, disposable, catch-all & SMTP verifier | Default: **Keep** |
| **7. Layer 6 — BounceBan API + Free-Mode Live-Website Attestation** | Built into `pipelines/verification/multi_layer_verifier.py` | HTTPS + Disk Cache | Paid BounceBan Waterfall API when credits > 0 + Automatic Zero-Cost Live-Website HTML/mailto Attestation fallback when credits == 0 | Default: **Keep (Mandatory)** |

*Also ask:* "Are there any additional services or scrapers you want added to `Services/` for this project (e.g., Apify actors, Playwright headless browser service, HubSpot/Notion sync service, or custom vertical scrapers)?"

### Stage 4: Repo-Scoped MCP Servers, Plugins & API Keys
Ask the user for the project's isolated MCP credentials:
1. **Repo-Scoped Composio Consumer API Key (`x-consumer-api-key`):**
   - Ask for the dedicated `ck_...` API key for this repository so it never touches `sportsvector` (`${VECTOR_ACADEMY_COMPOSIO_KEY}`) or `ringassist` (`<other_project_composio_key>`).
2. **Composio Toolkits to Connect:**
   - Default Vector Academy toolkits: `gmail`, `googlesheets`, `googledocs`, `googlecalendar`, `calendly`.
   - Ask which of these to connect right now and whether any additional Composio toolkits (e.g., `hubspot`, `notion`, `slack`, `linear`) should be added.
3. **Repo-Scoped Apollo MCP Server (`https://mcp.apollo.io/mcp`):**
   - **Critical Isolation Lesson from Vector Academy:** If the MCP server in `mcp_config.json` is named `"apollo"`, it will share the global OAuth token cached by other projects (such as `widad@ring-assist.net`).
   - Therefore, ALWAYS name the Apollo MCP server **`"apollo-<project-slug>"`** inside `.agents/plugins/<project-slug>-mcp/mcp_config.json` and `.mcp.json`. This forces Antigravity/Claude to register a distinct tool namespace (`<project-slug>-mcp_apollo-<project-slug>`) with its own isolated OAuth session!
4. **BounceBan API Key (Optional):**
   - Ask if the project has a dedicated `BOUNCEBAN_API_KEY` or if it should use the default key with automatic Free-Mode Live-Website Attestation fallback.

### Stage 5: Multi-Resource Registries (`registries/`)
Confirm the initial entries to populate inside `registries/`:
1. `registries/mailboxes.md` — Initial sender mailbox email(s), daily send caps (default `50–55/day`), and target bounce ceiling (`<2.0%`, target `0.0%`).
2. `registries/sheets-and-docs.md` — Master Google Sheet tabs, standardized 16-column schema (`A:P`), and Google Docs playbooks/copybooks.
3. `registries/calendly-and-links.md` — Product landing page URLs, special conversion offer URLs (like Vector Academy's Subsidy Program), and Calendly booking URLs.
4. `registries/apollo-sequences.md` — Planned 6-step automated email sequences by vertical/region.

### Stage 6: Implementation Plan Approval & Execution
Present a structured implementation plan artifact (`implementation_plan.md`) summarizing all decisions from Stages 1–5. Once the user approves, execute Phase 3, Phase 4, and Phase 5 below.

---

## Utility Scripts (CLI Bootstrapper)

This skill includes a multi-command CLI script at `scripts/bootstrap_outreach_repo.py` that automates directory scaffolding, service cloning, repo-scoped MCP setup, rate-limited Composio OAuth management, and installation verification.

All subcommands require `--output <file.json>` (following the file-output rule so large payloads never flood stdout) and enforce cross-process file-lock rate limiting (`1 req/sec` default via `time.monotonic()`).

### 1. `init-scaffold` — Scaffold the 4-Tier Repository & Core Files
Creates the complete 4-tier folder topology (`memory/`, `memory/sessions/`, `specs/`, `registries/`, `Services/`, `pipelines/config/`, `pipelines/scraping/`, `pipelines/enrichment/`, `pipelines/verification/`, `pipelines/apollo_sync/`, `pipelines/composio_sync/`, `data/cache/`, `data/raw_maps/`, `data/enriched/`, `data/verified_batches/`, `.agents/plugins/`, `.agents/skills/`) and generates `.gitignore`, `.agents/plugins.json`, `.agents/skills.json`, and the foundational pipelines.

```powershell
uv run python ".agents/skills/outreach-system-architect/scripts/bootstrap_outreach_repo.py" init-scaffold --repo-root "C:\path\to\new-repo" --project-slug "my-project" --product-name "My Product" --product-url "https://myproduct.com" --parent-name "Parent Co" --parent-url "https://parent.com" --sender-email "sales@myproduct.com" --composio-key "ck_YOUR_KEY" --output "C:\path\to\new-repo\data\cache\init_scaffold_report.json"
```

### 2. `provision-services` — Clone/Copy Selected Services & Generate `Services/docker-compose.yml`
Copies `google-maps-scraper-kit` from the local reference install (`Services/google-maps-scraper-kit`) and clones the selected open-source repositories (`openserp`, `reacher`, `truemail`, `email-verifier`) into `<repo-root>/Services/`, then writes `<repo-root>/Services/docker-compose.yml` and `<repo-root>/Services/README.md`.

```powershell
uv run python ".agents/skills/outreach-system-architect/scripts/bootstrap_outreach_repo.py" provision-services --repo-root "C:\path\to\new-repo" --services google-maps-scraper-kit openserp reacher truemail email-verifier --source-services-dir "Services" --output "C:\path\to\new-repo\data\cache\provision_services_report.json"
```

### 3. `setup-mcp` — Configure Repo-Scoped MCP Isolation (`.mcp.json` & `.agents/plugins/<slug>-mcp/`)
Writes `<repo-root>/.mcp.json` and `<repo-root>/.agents/plugins/<project-slug>-mcp/mcp_config.json` with the isolated Composio API key and the namespaced `apollo-<project-slug>` server so global `~/.gemini/config/` and other repositories are never affected.

```powershell
uv run python ".agents/skills/outreach-system-architect/scripts/bootstrap_outreach_repo.py" setup-mcp --repo-root "C:\path\to\new-repo" --project-slug "my-project" --composio-key "ck_YOUR_KEY" --output "C:\path\to\new-repo\data\cache\setup_mcp_report.json"
```

### 4. `composio-auth` — List or Initiate Rate-Limited Composio OAuth Connections
Queries `https://connect.composio.dev/mcp` using the repo's `.mcp.json` key to either list active accounts (`--action list`) or generate OAuth redirect URLs (`--action add`) for the selected toolkits.

```powershell
uv run python ".agents/skills/outreach-system-architect/scripts/bootstrap_outreach_repo.py" composio-auth --repo-root "C:\path\to\new-repo" --action add --toolkits gmail googlesheets googledocs googlecalendar --alias "primary_account" --output "C:\path\to\new-repo\data\cache\composio_auth_report.json"
```

### 5. `verify-install` — Audit 4-Tier Integrity & Run 6-Layer Verification Self-Test
Verifies that all required Tier 1–4 files exist, confirms zero unauthorized files exist at the repository root, and executes the 6-Layer Email Verification Waterfall self-test.

```powershell
uv run python ".agents/skills/outreach-system-architect/scripts/bootstrap_outreach_repo.py" verify-install --repo-root "C:\path\to\new-repo" --test-email "sales@myproduct.com" --test-website "https://myproduct.com" --output "C:\path\to\new-repo\data\cache\verify_install_report.json"
```

---

## Reference Blueprints (`references/`)

Before writing or customizing the markdown and pipeline files for a new company, read the corresponding reference blueprint in `references/`:

1. **[`references/vector-academy-case-study.md`](./references/vector-academy-case-study.md):**
   - Complete architectural record of how **Vector Academy** (`sportsvector`) was designed, every ADR decision (`ADR-001` to `ADR-006`), the exact folder hierarchy, and the lessons learned from `RingAssist`.
2. **[`references/templates-tier1-brain.md`](./references/templates-tier1-brain.md):**
   - Detailed templates and required sections for `PROFILE.md`, `AGENTS.md` (with `PROFILE.md` embedded inside it), `CLAUDE.md` (pointing to `AGENTS.md`), and `ARCHITECTURE.md`.
3. **[`references/templates-tier2-memory-and-specs.md`](./references/templates-tier2-memory-and-specs.md):**
   - Templates for `memory/CURRENT_STATE.md`, `memory/DECISIONS.md`, `memory/OUTREACH_LEDGER.md`, `memory/sessions/YYYY-MM-DD-session-001.md`, and `specs/01..05-*.md`.
4. **[`references/templates-tier3-mcp-and-registries.md`](./references/templates-tier3-mcp-and-registries.md):**
   - Templates for `.mcp.json`, `.agents/plugins/<project-slug>-mcp/mcp_config.json`, `registries/mailboxes.md`, `registries/sheets-and-docs.md` (16-column master schema `A:P`), `registries/calendly-and-links.md`, and `registries/apollo-sequences.md`.
5. **[`references/templates-tier4-services-and-pipelines.md`](./references/templates-tier4-services-and-pipelines.md):**
   - Reference architecture for `Services/docker-compose.yml` and the 6 Python modules in `pipelines/` (`settings.py`, `multi_layer_verifier.py`, `academy_enricher.py`, `academy_maps_scraper.py`, `prepare_apollo_batch.py`, `workspace_manager.py`).

---

## Rate Limiting

All external API and MCP calls in `scripts/bootstrap_outreach_repo.py` and `pipelines/` enforce strict cross-process file-lock rate limiting:
- **Composio MCP (`https://connect.composio.dev/mcp`):** Max `1 request / second` using `time.monotonic()` + file lock in `data/cache/.ratelimit.lock`. Retries transient HTTP `5xx` errors with exponential backoff (`2s`, `4s`, `8s`) and raises `RateLimitError` on HTTP `429`.
- **Google DoH DNS (`https://dns.google/resolve`) & Disify (`https://www.disify.com/api/email/`):** Cached in `data/cache/mx_gateway_cache.json` and `data/cache/bounceban_cache.json` so repeated domain/email checks consume zero network calls.
- **Microsoft 365 Enumeration (`https://login.microsoftonline.com/common/GetCredentialType`):** Inspects `ThrottleStatus`; automatically backs off and defers to Layer 3–6 if Microsoft throttles directory lookups.
- **Google Maps Scraper (`http://localhost:8080`):** Run one scraping job at a time on a local IP (`depth 5` default) to prevent Google Maps IP blocks.
- **Apollo Outbound Sequences:** Capped at `50–55 emails / day` per sender mailbox with a hard `< 2.0%` bounce ceiling (`0.0%` target).

---

## Common Mistakes to Avoid

1. **Naming the Repo-Scoped Apollo MCP Server `"apollo"` Instead of `"apollo-<project-slug>"`:**
   - If you name the server `"apollo"` in `.agents/plugins/<slug>-mcp/mcp_config.json`, Antigravity will reuse the global `"apollo"` OAuth session from another project (e.g., `widad@ring-assist.net`). Always namespace it as `"apollo-<project-slug>"` (e.g., `"apollo-vector-academy"`) and call tools on `ServerName: "<slug>-mcp_apollo-<project-slug>"`.
2. **Dumping Temporary `.html`, `.csv`, `.json`, or `.py` Files in the Repository Root:**
   - Never run `curl ... -o page.html` in the repo root without cleaning it up or storing it in `data/cache/`. The root directory is reserved strictly for `AGENTS.md`, `CLAUDE.md`, `PROFILE.md`, `ARCHITECTURE.md`, `.mcp.json`, `.gitignore`, and the top-level directories (`Services/`, `pipelines/`, `registries/`, `specs/`, `memory/`, `data/`, `.agents/`).
3. **Forgetting to Embed `PROFILE.md` Inside `AGENTS.md`:**
   - Always write the standalone `PROFILE.md` file AND embed the product/company profile section directly inside `AGENTS.md`, then have `CLAUDE.md` instruct the agent to read `AGENTS.md` for everything.
4. **Fabricating `<first-word>.com` Domains or Enrolling Unverified Emails into Apollo:**
   - Never guess `<first-word-of-company>.com` domains and never enroll a contact into Apollo unless `safe_to_send == True` from the 6-Layer Email Verification Waterfall.
