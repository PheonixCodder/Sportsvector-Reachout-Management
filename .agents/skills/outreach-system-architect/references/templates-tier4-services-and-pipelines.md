# Tier 4 Templates — `Services/` Docker Stack & `pipelines/` Execution Scripts

> **Reference Guide:** This document details the Tier 4 infrastructure (`Services/`) and modular Python execution scripts (`pipelines/`) built for Vector Academy (`sportsvector`). The CLI bootstrapper (`scripts/bootstrap_outreach_repo.py`) automatically provisions and adapts these files for new repositories.

---

## 1. Unified `Services/docker-compose.yml` Architecture

All external cloned repositories live inside `<repo-root>/Services/` and are orchestrated by a single `Services/docker-compose.yml` using clean port bindings and optional Docker Compose profiles (`verifiers`, `all`):

| Container Service | Port Binding | Image / Build Context | Profile | Purpose |
| :--- | :---: | :--- | :---: | :--- |
| `google-maps-scraper` | `8080:8080` | `gosom/google-maps-scraper:latest` | Default | Local Google Maps scraping service (`POST /api/v1/jobs`) with volume `./google-maps-scraper-kit/gmapsdata:/gmapsdata` |
| `openserp` | `7000:7000` | Build `./openserp` (`serve -a 0.0.0.0 -p 7000`) | Default | Multi-engine SERP API (Google, Bing, DuckDuckGo) for LinkedIn X-Ray & website discovery |
| `reacher` | `8081:8080` | `reacherhq/backend:latest` | `verifiers` | Layer 3 Rust deep SMTP, catch-all, disposable & mailbox reachability verifier |
| `truemail` | `8082:8082` | `./truemail` (`truemail-rb/truemail`) | `verifiers` | Layer 4 Ruby configurable Regex, MX & SMTP `RCPT TO` email validator |
| `email-verifier` | `8083:8083` | `./email-verifier` (`umuterturk/email-verifier`) | `verifiers` | Layer 5 Go high-concurrency syntax, DNS/MX, catch-all & SMTP verifier |

---

## 2. Modular Python Pipelines (`pipelines/`)

Never write numbered batch scripts (`apply_batch1.py`). Instead, every repository uses these 6 modular, parameterized Python scripts inside `pipelines/`:

### 1. `pipelines/config/settings.py`
- Resolves `REPO_ROOT = Path(__file__).resolve().parents[2]` and reads `<repo-root>/.mcp.json`.
- Exposes `get_composio_config()` (returns `(mcp_url, api_key)`), `get_apollo_mcp_url()`, service URLs (`GMAPS_SCRAPER_URL`, `OPENSERP_URL`, `REACHER_URL`, `TRUEMAIL_URL`, `GO_VERIFIER_URL`), cache file paths (`data/cache/bounceban_cache.json`, `data/cache/mx_gateway_cache.json`), and `MASTER_SHEET_COLUMNS` (the 16-column schema `A:P`).

### 2. `pipelines/verification/multi_layer_verifier.py`
Implements the **6-Layer Email Verification Waterfall** (`verify_email_waterfall()`):
- **Layer 1:** RFC syntax check, role-trap & tech-vendor blocklist (`noreply@`, `privacy@`, `dpo@`, `sentry.io`, `wixpress.com`), Google DoH MX/SPF/DMARC lookup (`https://dns.google/resolve`), and Mail Gateway Fingerprinting (`m365`, `google_workspace`, `mimecast`, `proofpoint`, `barracuda`, `mailinblack`, `zoho`, `custom_smtp`).
- **Layer 2 (`check_m365_tenant_and_mailbox`):** When `gateway == "m365"`, queries `getuserrealm.srf` and `https://login.microsoftonline.com/common/GetCredentialType`:
  - `IfExistsResult == 0` -> Definitively active M365 mailbox (`safe_to_send = True`, `score = 97`).
  - `IfExistsResult == 1` -> Definitively non-existent M365 mailbox (`safe_to_send = False`, `result = "undeliverable_m365_user_not_found"`).
- **Layers 3–5 (`probe_local_oss_verifiers`):** Queries local Reacher (`:8081`), Truemail (`:8082`), and Go Email Verifier (`:8083`) if running.
- **Layer 6 (`BounceBan API + Zero-Cost Live-Website Attestation Fallback`):**
  - Uses BounceBan Waterfall API (`https://api-waterfall.bounceban.com/v1/verify/single`) when paid credits > 0 and caches results permanently in `data/cache/bounceban_cache.json`.
  - Automatically falls back to Zero-Cost Free Mode (`disify.com` + live-website HTML/`mailto:` crawling across `/`, `/contact`, `/contact-us`, `/about`, `/about-us`, `/team`, `/impressum`) when credits == 0 or `--free-mode` is passed. Never marks unattested synthesized guesses as `safe_to_send = True`.

### 3. `pipelines/enrichment/academy_enricher.py` (or `<vertical>_enricher.py`)
Implements **Zero-Credit Decision-Maker & Personalization Enrichment**:
- Crawls the business's homepage and internal leadership/contact subpages (`/about`, `/team`, `/coaches`, `/management`, `/contact`, `/impressum`).
- Queries OpenSERP (`http://localhost:7000/mega/search`) for LinkedIn profiles matching leadership titles (`Founder`, `Owner`, `Managing Director`, `Academy Director`, `Technical Director`, `General Manager`, `Head Coach`) when not listed on the website.
- Extracts vertical tags, program/venue highlights, and operational friction signals (e.g., WhatsApp links, Google Forms, manual registration), then generates a tailored `Custom Pain Opener` and runs the discovered email through `verify_email_waterfall()`.

### 4. `pipelines/scraping/academy_maps_scraper.py` (or `lead_maps_scraper.py`)
- Parameterized CLI wrapper around `Services/google-maps-scraper-kit/scripts/scrape.py` accepting `--region`, `--sport` (or `--vertical`), `--depth`, `--socials`, and `--dry-run`.
- Always writes raw CSVs to `data/raw_maps/<region>_<vertical>_<city>_<YYYY-MM-DD>.csv`.

### 5. `pipelines/apollo_sync/prepare_apollo_batch.py`
- Filters enriched CSVs from `data/enriched/` down to 100% deduplicated, `Safe To Send == TRUE` contacts up to `--daily-limit` (default `50`), writing the ready-to-enroll batch to `data/verified_batches/`.

### 6. `pipelines/composio_sync/workspace_manager.py`
- Parameterized CLI (`--status`, `--connect <toolkits...>`, `--alias <name>`) that talks strictly to `https://connect.composio.dev/mcp` using the repo-local `.mcp.json` API key.
