# Tier 1 Templates — `PROFILE.md`, `AGENTS.md`, `CLAUDE.md` & `ARCHITECTURE.md`

> **Usage:** When scaffolding a new project with `outreach-system-architect`, populate these four Tier 1 files at the repository root using the findings from Stage 1 and Stage 2 of the Discovery Interview and your automated web research of the product and parent company websites.

---

## 1. `PROFILE.md` Required Sections

1. **Corporate Hierarchy Table (Parent Company vs. Target Product):**
   - Entity Name, Role in Outreach (`Primary Product Being Sold` vs. `Parent Company & Authority Anchor`), Canonical URL, Core Positioning.
   - Institutional backing, awards/grants, technology partners, customer logos, and sibling products for cross-sell credibility.
2. **Target Product Deep-Dive:**
   - Headline, core promise, primary sender domain/mailboxes.
   - **The 3 Core Problems Solved & Platform Pillars:** Map each customer operational pain point (e.g., scattered WhatsApp communication, financial/fee leakage, disconnected schedules/operations) to the specific product pillar and concrete UI examples/metrics from the website.
3. **Stakeholder Value Matrix:**
   - Markdown table mapping each buyer/user persona (Economic Buyers, Operational Directors, Frontline Staff/Coaches, End Users/Parents/Customers) to their specific pain points and product value proposition.
4. **Strategic Differentiators & High-Converting Hooks:**
   - Purpose-built positioning, special conversion offers (e.g., Subsidy Program, Free Trial, Audit/Demo), regional/bilingual support, and onboarding speed.
5. **Ideal Customer Profile (ICP) & Target Verticals:**
   - Target sub-verticals, Geographic Tiers (Tier 1, Tier 2, Tier 3), and Primary vs. Secondary Decision-Maker Titles.
6. **Outreach Personalization & Copy Framework:**
   - Definitions for `{{first_name}}`, `{{company_name}}`, `{{vertical_tag}}`, `{{program_or_venue_highlight}}`, and `{{custom_pain_opener}}`.

---

## 2. `AGENTS.md` Required Sections (Must Embed `PROFILE.md`)

`AGENTS.md` is the master operational brain loaded automatically at the start of every session. It **MUST** contain:

1. **Section 1 — Mandatory Session Lifecycle Protocol (Anti-Amnesia System):**
   - **Phase A (Session Boot Sequence):** Read `memory/CURRENT_STATE.md`, `memory/DECISIONS.md`, `memory/OUTREACH_LEDGER.md`, `registries/*.md`, and `ARCHITECTURE.md` before running any command. Never contradict a `LOCKED` decision in `memory/DECISIONS.md`.
   - **Phase B (Session Execution Rules):** Zero root directory sprawl; no numbered one-off batch scripts (`apply_batch1..43.py` is banned); no shoot-and-forget operations.
   - **Phase C (Session Shutdown Sequence):** Update `memory/CURRENT_STATE.md`, `memory/OUTREACH_LEDGER.md`, `memory/DECISIONS.md`, `registries/*.md`, and write `memory/sessions/YYYY-MM-DD-session-NNN.md`.
2. **Section 2 — Embedded Company & Product Profile (`PROFILE.md`):**
   - Embed the full product and parent company profile directly inside `AGENTS.md` so any agent reading `AGENTS.md` immediately knows the exact product pillars, ICP, and messaging hooks without needing an extra file read.
3. **Section 3 — Repository Directory Architecture:**
   - Full ASCII tree of the 4-tier repository structure.
4. **Section 4 — Repo-Scoped MCP Server Architecture (Composio & Apollo):**
   - Exact Composio endpoint, repo-scoped `x-consumer-api-key`, connected account IDs, and CLI commands (`python pipelines/composio_sync/workspace_manager.py --status`).
   - Exact namespaced Apollo MCP server name (`<project-slug>-mcp_apollo-<project-slug>`), authenticated workspace user/team IDs, and the 5 mandatory Apollo rules (Zero-Credit Protection, Mailbox Discovery First, Sequence Verification, Deduplication & Account Creation, and 6-Layer Verification Gate).
5. **Section 5 — The 4-Stage End-to-End Outreach Pipeline:**
   - Stage 1 (Multi-Region Scraping & SERP Discovery), Stage 2 (Zero-Credit Decision-Maker Enrichment & AI Personalization), Stage 3 (6-Layer Email Verification Waterfall), and Stage 4 (Apollo Sequence Enrollment & Composio Sync).

---

## 3. `CLAUDE.md` Required Structure

`CLAUDE.md` must explicitly redirect Claude Code and all Claude agents to `AGENTS.md`:

```markdown
# CLAUDE.md — <Product Name> Outreach & Operations Repository

> **MANDATORY DIRECTIVE FOR ALL CLAUDE & AI AGENT SESSIONS:**
> **Check [`AGENTS.md`](./AGENTS.md) for everything.**

`AGENTS.md` is the **Single Source of Truth and Master Operational Constitution** for this repository.

## Immediate Session Boot Sequence
1. Read [`AGENTS.md`](./AGENTS.md) (includes embedded [`PROFILE.md`](./PROFILE.md))
2. Read [`ARCHITECTURE.md`](./ARCHITECTURE.md)
3. Read [`memory/CURRENT_STATE.md`](./memory/CURRENT_STATE.md)
4. Read [`memory/DECISIONS.md`](./memory/DECISIONS.md)
5. Read [`registries/`](./registries/) (`mailboxes.md`, `sheets-and-docs.md`, `calendly-and-links.md`, `apollo-sequences.md`)
```

---

## 4. `ARCHITECTURE.md` Required Sections

1. **Architectural Philosophy:** The 5 pillars (4-Tier Repo Topology, Deterministic Cross-Session Memory, Multi-Resource Registries, Strict Repo-Scoped MCP Isolation, Zero-Bounce 6-Layer Email Verification & Zero-Credit Enrichment).
2. **Mermaid Sequence Diagram:** End-to-end flow from Session Boot -> Google Maps (`:8080`) & OpenSERP (`:7000`) -> Enricher -> 6-Layer Verifier -> Composio Google Sheets -> Apollo Sequence Enrollment -> Composio Gmail & Calendly Monitoring -> Session Shutdown Ledger Update.
3. **Deep-Dive on the 6-Layer Email Verification Stack:** Complete technical specification of Layers 1 through 6.
4. **Deep-Dive on the Zero-Credit Decision-Maker & Personalization Engine:** Multi-page website crawling, OpenSERP LinkedIn X-Ray, operational metadata extraction, and tailored opener templates.
5. **Multi-Resource Registry & Memory Governance:** How `registries/*.md` and `memory/*.md` stay synchronized.
