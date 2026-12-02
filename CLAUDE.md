# CLAUDE.md — Vector Academy Outreach & Operations Repository

> **MANDATORY DIRECTIVE FOR ALL CLAUDE & AI AGENT SESSIONS:**
> **Check [`AGENTS.md`](./AGENTS.md) for everything.**

`AGENTS.md` is the **Single Source of Truth and Master Operational Constitution** for this repository (`<repo-root>`).

## Immediate Session Boot Sequence

Before running any tool, writing any file, or answering any operational request, you **MUST** read the following files in order:

1. **[`AGENTS.md`](./AGENTS.md)** — Contains the complete operational constitution, embedded **`PROFILE.md`** product dossier for **Vector Academy** (`https://academy.sportsvector.co/`) and parent company **Sports Vector** (`https://sportsvector.co/`), repo-scoped MCP configurations, folder rules, and pipeline workflows.
2. **[`ARCHITECTURE.md`](./ARCHITECTURE.md)** — Contains the complete end-to-end technical blueprint for the 4-Tier Spec + Memory + Registry + Services system, the 6-Layer Email Verification Waterfall, and the Zero-Credit Academy Decision-Maker & Personalization Engine.
3. **[`memory/CURRENT_STATE.md`](./memory/CURRENT_STATE.md)** — Contains the live snapshot of what was accomplished in previous sessions, active queues, service health, and immediate next actions.
4. **[`memory/DECISIONS.md`](./memory/DECISIONS.md)** — Contains the immutable Architecture Decision Records (ADRs). **Never contradict or undo a decision recorded in `memory/DECISIONS.md` without explicit user approval.**
5. **[`registries/`](./registries/)** — Check [`registries/mailboxes.md`](./registries/mailboxes.md), [`registries/sheets-and-docs.md`](./registries/sheets-and-docs.md), [`registries/calendly-and-links.md`](./registries/calendly-and-links.md), and [`registries/apollo-sequences.md`](./registries/apollo-sequences.md) for all active mailboxes, Google Sheets/Docs IDs, Calendly links, and Apollo Sequence IDs.

---

## Core Invariants Summary (Full Details in [`AGENTS.md`](./AGENTS.md))

- **Product Focus:** We are selling **Vector Academy** (`https://academy.sportsvector.co/`), the all-in-one operating system for sports academies (Communication, Finance, General Management & Performance), developed by parent company **Sports Vector** (`https://sportsvector.co/`).
- **Repo-Scoped MCP Isolation:** Use only the repo-scoped MCP configurations in [`.mcp.json`](./.mcp.json) and [`.agents/plugins/vector-academy-mcp/mcp_config.json`](./.agents/plugins/vector-academy-mcp/mcp_config.json) (Composio API key `${VECTOR_ACADEMY_COMPOSIO_KEY}` and Apollo MCP `https://mcp.apollo.io/mcp`). Never modify global `~/.gemini/config` or any other repository (`ringassist`).
- **Zero Root Sprawl:** Never dump ad-hoc `.py`, `.csv`, `.json`, or `.png` files in the repository root. Put services in `Services/`, executable workflows in `pipelines/`, specs in `specs/`, resource registries in `registries/`, session logs in `memory/`, and working datasets in `data/`.
- **Mandatory Session Shutdown Update:** At the end of every work session or major task, update `memory/CURRENT_STATE.md`, `memory/OUTREACH_LEDGER.md`, `memory/DECISIONS.md` (if a decision was made), and create/update today's session log in `memory/sessions/`.
