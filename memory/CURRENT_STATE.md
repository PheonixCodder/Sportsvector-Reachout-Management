# CURRENT_STATE.md — Vector Academy Live System & Outreach Snapshot

> **Last Updated:** `2026-12-01` (Session 002 — `Services/humanizer` + `Services/email-marketing-bible` Integrated, Both Sequences Upgraded to `6 Steps` (`3-Thread × 2-Touch`), `7,932` Emails Linted (`0` Violations), Priority Contacts Synced, and Live Outreach Responses Google Doc + `.docx` Created)
> **Rule:** Every agent session MUST read this file on startup and update it before concluding.

---

## 1. Executive Summary of Current State

- **Target Product:** **Vector Academy** (`https://academy.sportsvector.co/`) — *"The Operating System for Sports Academies"* (Communication, Finance, General Management & Performance), developed by parent company **Sports Vector** (`https://sportsvector.co/`).
- **Locked Outbound Strategy (`ADR-008`, `ADR-009` & `ADR-010`):**
  - **Exclusive Sender Mailbox:** **`sales@sportsvector.co`** (`6b0175ccab5430002047ffec` · `55/day` on Sequence 1 + `55/day` on Sequence 2 campaign limits; mailbox-level `email_daily_threshold` upgraded to **`90/day`**, **`12/hour`**, **`300s` spacing**, `deliverability_score: 88/100`; sign-off: **`Sales Vector Team`** with `QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.`).
  - **Unified Product Pricing:** **`$300 / month` or `$2,000 / year`** (saves `$1,600/year`), paired with a free demo and the **Vector Academy Subsidy Program** (`https://academy.sportsvector.co/subsidy-program`).
  - **Interested-Reply Demo Videos Google Drive Folder:** `https://drive.google.com/drive/folders/1YKjonTeJnu6b2FtJ6VqELzwCtr0ule5i?usp=drive_link` (sent immediately whenever a prospect replies *"Yes"* / *"Send demo video"*).
  - **6-Step Humanized Architecture (`SPEC-06`):** Both Sequence 1 (`6b02f52f9d50b10018d555e1`) and Sequence 2 (`6b02f52e67a65f000c264494`) now run **6 steps (`3 Threads × 2 Touches`: Steps 1, 3, 5 = `new_thread`; Steps 2, 4, 6 = `reply_to_thread`)**. All **`7,932` rendered steps** (`1,322` verified corporate leads × `6` steps) passed `humanizer_and_emb_linter.py` with **`0` violations** (`100%` synced to Master Sheet `1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw`, and top **`599 / 968`** MENA/Padel/Cricket/Named commercial contacts already updated in Apollo — hitting today's `600 / 24h` Apollo API ceiling cleanly at `data/cache/rewrite_6step_sync_checkpoint.json`, covering nearly 7 days of `90/day` sending; next 24h reset wakeup scheduled automatically for remaining `369`).
  - **Outreach Responses Dossier (`Google Doc` + `.docx`):** Created **[Vector Academy — Sports Academies & Clubs Outreach Responses](https://docs.google.com/document/d/1XEqjEOtco_J5ooDSpxz9iXRTwq16kWbaf2SMkP3un5I/edit)** (`1XEqjEOtco_J5ooDSpxz9iXRTwq16kWbaf2SMkP3un5I`) + local [`Vector_Academy_Outreach_Responses.docx`](../data/verified_batches/Vector_Academy_Outreach_Responses.docx) documenting all **`14` verbatim inbound responses** (`1` explicit unsubscribe, `2` declines, `1` secretary reply w/ Demo Videos sent, `3` redirects, `1` OOO w/ VP referral, `6` club/ticket auto-acknowledgements).

---

## 2. Infrastructure & MCP Connectivity Status

| Subsystem | Endpoint / Config Location | Status | Notes / Next Step |
| :--- | :--- | :--- | :--- |
| **Composio MCP (Repo-Scoped)** | `https://connect.composio.dev/mcp` (`x-consumer-api-key: ${VECTOR_ACADEMY_COMPOSIO_KEY}` in `.mcp.json` & `.agents/plugins/vector-academy-mcp/mcp_config.json`) | **ACTIVE (`sales@sportsvector.co`)** | Connected: `apollo_plover-cook` (`ca_ituR79yS29D9`), `gmail_urson-deride`, `googlesheets_eke-droopt`, `googledocs_stigma-tyrr`, `googlecalendar_parang-groff`, `googledrive_brail-amula` (all under alias `primary_vector`). |
| **Apollo MCP (Repo-Scoped)** | `https://mcp.apollo.io/mcp` (`vector-academy-mcp_apollo-vector-academy` in `.mcp.json` & `.agents/plugins/vector-academy-mcp/mcp_config.json`) | **ACTIVE (`sales@sportsvector.co`)** | Connected to Sales Vector (`user_id: 6b0175cdab5430002048013e`, `team_id: 6b0175ccab5430002047ffed`). Completely isolated from RingAssist's global `apollo` server. |
| **Google Maps Scraper (`:8080`) & OpenSERP (`:7000`)** | `Services/docker-compose.yml` (`vector-academy-gmaps-scraper` & `vector-academy-openserp`) | **RUNNING IN DOCKER** | Scraped `216` Google Maps listings + `33` SERP sites across Doha, Riyadh, Jeddah, Dubai, London/Birmingham, and Sydney/Melbourne -> verified `+57` brand-new corporate academies. |
| **6-Layer Python Verification Waterfall + Deep Unlock Engine** | `pipelines/verification/multi_layer_verifier.py` & `pipelines/enrichment/unlock_held_and_tab4_leads.py` | **Operational (`1,322` Verified Safe Corporate Leads)** | Verified `1,322` `Safe To Send = TRUE` corporate leads (`582` Brand-New + `740` Follow-Up); blocked `51` non-existent M365 users and `86` dead-MX domains before a single bounce could occur. |
| **Live Apollo Enrollment Runner** | `pipelines/apollo_sync/enroll_apollo_wave.py` | **COMPLETE (`1,321` Enrolled)** | Enrolled `582` contacts into **Sequence 1** (`6b02f52f9d50b10018d555e1`) and `739` contacts into **Sequence 2** (`6b02f52e67a65f000c264494`). |

---

## 3. Active Outreach Queues & Master Google Sheet Tabs (`1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw`)

> **Master Read/Write Google Sheet:** **[Vector Academy — Master Outreach & Deduplicated Leads](https://docs.google.com/spreadsheets/d/1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw/edit)** (`1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw`)
> **Read-Only Legacy Files (`ADR-007`):** `Cricket Leadgen (Widad)`, `sydney_verified_clubs`, `bahrain_verified_clubs`, and `Widad Crictier ReachOut` are locked as 100% Read-Only and were never modified.

| Master Sheet Tab (`1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw`) | Tab `gid` | Total Rows | Verified `Safe To Send = TRUE` & Enrollment Status | Local CSV Artifact (`data/verified_batches/`) |
| :--- | :---: | :---: | :--- | :--- |
| **1. `Brand New Uncontacted Leads`** | `695179020` | `913` | **`582` Verified Corporate Leads (`100%` Enrolled in Apollo Seq 1 `6b02f52f9d50b10018d555e1`)** (`464` Football, `58` Padel, `60` Cricket) | [`seq1_brand_new_350_apollo_import.csv`](../data/verified_batches/seq1_brand_new_350_apollo_import.csv) |
| **2. `Contacted 1x (Follow-Up Queue)`** | `45372599` | `1,277` | **`740` Verified Corporate Leads (`739` Enrolled in Apollo Seq 2 `6b02f52e67a65f000c264494`)** (`677` Football, `59` Padel, `4` Cricket) | [`seq2_followup_433_apollo_import.csv`](../data/verified_batches/seq2_followup_433_apollo_import.csv) |
| **3. `Verified By Sport (783 Ready)`** | `535459384` | **`1,322`** | **`1,141` Football + `117` Padel + `64` Cricket** (`100%` `Safe To Send = TRUE`) | [`verified_football_1141.csv`](../data/verified_batches/verified_football_1141.csv), [`verified_padel_117.csv`](../data/verified_batches/verified_padel_117.csv), [`verified_cricket_64.csv`](../data/verified_batches/verified_cricket_64.csv) |
| **4. `Sequence Copybook & Reply Playbook`** | `877635378` | `14` | Complete 6-Step Cold + 6-Step Follow-Up Humanized Templates (`3-Thread × 2-Touch`) + `$300/mo or $2,000/yr` Pricing + Interested-Reply Script (`1YKjonTeJnu6b2FtJ6VqELzwCtr0ule5i`) | `data/cache/sequence_payload_generation_report.json` |
| **5. `Replied & Do-Not-Auto-Enroll`** | `292183135` | `22` | Historical replies held out of auto-enrollment | `data/enriched/03_replied_and_do_not_auto_enroll.csv` |
| **6. `High-Fit Needs Email Enrichment`** | `2038689559` | `88` | **`35` Curated Sydney & Bahrain Corporate Clubs Unlocked** (`16` brand-new merged into Tab 1) | `data/enriched/04_high_fit_needs_email_enrichment.csv` |
