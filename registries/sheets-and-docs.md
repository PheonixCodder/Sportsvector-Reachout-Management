# Registry: Google Sheets, Google Docs & Word Documents (`registries/sheets-and-docs.md`)

> **Canonical Document & Spreadsheet Registry:** Tracks every Google Sheet, Tab GID, Google Doc, and local Word/Excel document managed via **Composio MCP** (`googlesheets_eke-droopt`, `googledocs_stigma-tyrr` — **ACTIVE** under alias `primary_vector` for `sales@sportsvector.co` with repo-scoped key `${VECTOR_ACADEMY_COMPOSIO_KEY}`).
> **Rule:** Whenever a new Google Sheet, tab, or Google Doc is created or connected, register its ID, GID, and schema here immediately so future sessions never lose track of it.

---

## 1. Registered Google Spreadsheets (`googlesheets`)

> **READ-ONLY PROTECTION RULE (`ADR-007`):** The 3 legacy spreadsheets (`Cricket Leadgen (Widad)`, `sydney_verified_clubs`, `bahrain_verified_clubs`) and the legacy Google Doc (`Widad Crictier ReachOut`) are **STRICTLY READ-ONLY**. All writes, status updates, and new outreach queues go exclusively to **`Vector Academy — Master Outreach & Deduplicated Leads`** (`1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw`).

| Sheet Alias | Spreadsheet Title | Google `spreadsheet_id` | Tab Name | Tab `gid` (`sheetId`) | Purpose & Target Vertical | Access Mode / Status |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| **`vector_academy_master`** | **[Vector Academy — Master Outreach & Deduplicated Leads](https://docs.google.com/spreadsheets/d/1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw/edit)** | `1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw` | `Sheet1` | `0` | Executive Summary & 17-Tab Legacy Audit Breakdown | **READ/WRITE MASTER (`26` summary rows)** |
| **`vector_academy_master`** | **[Vector Academy — Master Outreach & Deduplicated Leads](https://docs.google.com/spreadsheets/d/1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw/edit#gid=695179020)** | `1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw` | `Brand New Uncontacted Leads` | `695179020` | **`854` Brand New Leads** (`674` Corporate Domain + `180` Free Webmail) never emailed in `Widad Crictier ReachOut` | **READ/WRITE MASTER (`854` rows)** |
| **`vector_academy_master`** | **[Vector Academy — Master Outreach & Deduplicated Leads](https://docs.google.com/spreadsheets/d/1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw/edit#gid=45372599)** | `1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw` | `Contacted 1x (Follow-Up Queue)` | `45372599` | **`1,277` Contacted 1x Leads** (`850` Corporate Domain) emailed once in July/Aug 2026 with zero reply/bounce — ready for Follow-Up Sequence | **READ/WRITE MASTER (`1,277` rows)** |
| **`vector_academy_master`** | **[Vector Academy — Master Outreach & Deduplicated Leads](https://docs.google.com/spreadsheets/d/1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw/edit#gid=292183135)** | `1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw` | `Replied & Do-Not-Auto-Enroll` | `292183135` | **`22` Replied / Referral / Declined Orgs** (10 Warm Demo Requests, 5 OOO w/ Referral Emails, 2 Declines, 5 Auto-Acks) | **READ/WRITE MASTER (`22` rows)** |
| **`vector_academy_master`** | **[Vector Academy — Master Outreach & Deduplicated Leads](https://docs.google.com/spreadsheets/d/1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw/edit#gid=2038689559)** | `1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw` | `High-Fit Needs Email Enrichment` | `2038689559` | **`88` Curated Clubs** (`33` Sydney + `23` Bahrain + `32` rows missing emails) queued for website email discovery | **READ/WRITE MASTER (`88` rows)** |
| **`vector_academy_master`** | **[Vector Academy — Master Outreach & Deduplicated Leads](https://docs.google.com/spreadsheets/d/1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw/edit#gid=535459384)** | `1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw` | `Verified By Sport (783 Ready)` | `535459384` | **All `783` Verified `Safe To Send = TRUE` Corporate Leads** cleanly segmented by sport (`680` Football, `73` Padel, `30` Cricket) + assigned sequence (`Seq 1` vs `Seq 2`) + sender (`sales@sportsvector.co`) | **READ/WRITE MASTER (`783` rows)** |
| **`vector_academy_master`** | **[Vector Academy — Master Outreach & Deduplicated Leads](https://docs.google.com/spreadsheets/d/1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw/edit#gid=877635378)** | `1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw` | `Sequence Copybook & Reply Playbook` | `877635378` | **Full 2-Sequence Copybook & Interested-Reply Playbook** (`sales@sportsvector.co` only, `$300/mo or $2,000/yr` pricing, Demo Videos Google Drive link `1YKjonTeJnu6b2FtJ6VqELzwCtr0ule5i`, Seq 1 5-Step & Seq 2 4-Step scripts) | **READ/WRITE MASTER (`12` playbook rows)** |
| `cricket_leadgen_master` | **Cricket Leadgen (Widad)** ([Open Sheet](https://docs.google.com/spreadsheets/d/1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU/edit)) | `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU` | `ICC Cricket Council` | `0` | Global Cricket Councils & Federations | **`READ-ONLY (ADR-007)`** |
| `cricket_leadgen_master` | **Cricket Leadgen (Widad)** | `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU` | `US Football club` | `2041811212` | US Youth & Commercial Football Clubs | `ACTIVE` |
| `cricket_leadgen_master` | **Cricket Leadgen (Widad)** | `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU` | `UK Kids Football Academy` | `83760723` | UK Youth Football Academies | `ACTIVE` |
| `cricket_leadgen_master` | **Cricket Leadgen (Widad)** | `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU` | `Uk Padel` | `1791277788` | UK Padel Clubs & Academies | `ACTIVE` |
| `cricket_leadgen_master` | **Cricket Leadgen (Widad)** | `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU` | `UAE Football Academies` | `1905522722` | UAE Football & Soccer Academies | `ACTIVE` |
| `cricket_leadgen_master` | **Cricket Leadgen (Widad)** | `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU` | `Gothia Cup (Youth Football)` | `452617984` | International Youth Football Clubs (Gothia Cup) | `ACTIVE` |
| `cricket_leadgen_master` | **Cricket Leadgen (Widad)** | `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU` | `Nigeria` | `917076223` | Nigeria Sports Academies & Clubs | `ACTIVE` |
| `cricket_leadgen_master` | **Cricket Leadgen (Widad)** | `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU` | `Argentina ` | `946141763` | Argentina Sports Academies & Clubs | `ACTIVE` |
| `cricket_leadgen_master` | **Cricket Leadgen (Widad)** | `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU` | `Australia` | `2034907182` | Australia Sports Academies & Clubs | `ACTIVE` |
| `cricket_leadgen_master` | **Cricket Leadgen (Widad)** | `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU` | `New Zealand` | `1295043818` | New Zealand Sports Academies & Clubs | `ACTIVE` |
| `cricket_leadgen_master` | **Cricket Leadgen (Widad)** | `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU` | `Spain` | `857155228` | Spain Football & Padel Academies | `ACTIVE` |
| `cricket_leadgen_master` | **Cricket Leadgen (Widad)** | `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU` | `Middle East` | `1509961851` | Middle East / MENA Academies | `ACTIVE` |
| `cricket_leadgen_master` | **Cricket Leadgen (Widad)** | `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU` | `South Africa` | `1462566585` | South Africa Cricket & Sports Academies | `ACTIVE` |
| `cricket_leadgen_master` | **Cricket Leadgen (Widad)** | `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU` | `Turkey` | `1347264817` | Turkey Sports Academies & Clubs | `ACTIVE` |
| `cricket_leadgen_master` | **Cricket Leadgen (Widad)** | `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU` | `Saudi & Kuwait` | `1026097978` | Saudi Arabia & Kuwait Sports Academies | `ACTIVE` |
| `cricket_leadgen_master` | **Cricket Leadgen (Widad)** | `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU` | `Bahrain` | `1584862720` | Bahrain Sports Academies & Clubs | `ACTIVE` |
| `cricket_leadgen_master` | **Cricket Leadgen (Widad)** | `1jzT9N0-9dDBb3xzkuKSSlncsMYRY2PG4NVqgqbrvbOU` | `Major league cricket t20` | `1370932776` | Major League Cricket (MLC T20) Teams & Academies | `ACTIVE` |
| `sydney_verified_clubs` | **sydney_verified_clubs** ([Open Sheet](https://docs.google.com/spreadsheets/d/1pMuSsqGXZUv9mR4h1vW4d0A9BLXhFko1QMMQLIDQXro/edit)) | `1pMuSsqGXZUv9mR4h1vW4d0A9BLXhFko1QMMQLIDQXro` | `sydney_verified_clubs` | `1059571980` | Verified Sydney Sports Clubs & Academies | `ACTIVE (Owner: sales@sportsvector.co)` |
| `bahrain_verified_clubs` | **bahrain_verified_clubs** ([Open Sheet](https://docs.google.com/spreadsheets/d/1h9pcboz65GSvoaHhhbPkBZ8hFr25TP_k-P-7s4LHm0Q/edit)) | `1h9pcboz65GSvoaHhhbPkBZ8hFr25TP_k-P-7s4LHm0Q` | `bahrain_verified_clubs` | `1143957648` | Verified Bahrain Sports Clubs & Academies | `ACTIVE (Owner: sales@sportsvector.co)` |

---

## 2. Standard Master Google Sheet Column Schema (A–P)

Every Vector Academy lead sheet tab uses this standardized 16-column schema so `pipelines/` scripts can read and update columns deterministically:

| Col | Header Name | Description | Populated By |
| :---: | :--- | :--- | :--- |
| **A** | `Name` | Verified Decision-Maker Full Name (e.g., *Ahmed Al-Thani*) | `academy_enricher.py` |
| **B** | `Title` | Decision-Maker Role (e.g., *Founder & Academy Director*, *Head Coach*) | `academy_enricher.py` |
| **C** | `Company Name` | Clean Sports Academy Name (e.g., *Doha Elite Football Academy*) | `academy_maps_scraper.py` |
| **D** | `Email` | Corporate or Academy Leadership Email Address | `academy_enricher.py` |
| **E** | `Verification Status` | 6-Layer Waterfall Status (`deliverable (95)`, `free_mode_live_website (94)`, etc.) | `multi_layer_verifier.py` |
| **F** | `Safe To Send` | `TRUE` or `FALSE` (Hard gate for Apollo enrollment) | `multi_layer_verifier.py` |
| **G** | `Mail Gateway` | Fingerprinted Gateway (`m365`, `google_workspace`, `mimecast`, `custom_smtp`) | `multi_layer_verifier.py` |
| **H** | `Sport Vertical` | Primary Sport(s) (`Football`, `Cricket`, `Padel`, `Basketball`, `Multi-Sport`) | `academy_enricher.py` |
| **I** | `Program Highlights` | Extracted Age Groups / Squads (`U-8 to U-18 Youth Squads`, `Adult & Junior Clinics`) | `academy_enricher.py` |
| **J** | `Custom Pain Opener` | Tailored 1–2 sentence Vector Academy opener for sequence Step 1 / Step 4 | `academy_enricher.py` |
| **K** | `Website` | Official Academy Website URL | `academy_maps_scraper.py` |
| **L** | `Phone` | Academy Phone / WhatsApp Contact | `academy_maps_scraper.py` |
| **M** | `Person Linkedin Url` | Decision-Maker or Academy LinkedIn URL | `academy_enricher.py` / OpenSERP |
| **N** | `City & Country` | Geographic Location (e.g., *Doha, Qatar*, *Dubai, UAE*) | `academy_maps_scraper.py` |
| **O** | `Rating & Reviews` | Google Maps Rating & Review Count (e.g., *4.9 (142 reviews)*) | `academy_maps_scraper.py` |
| **P** | `Apollo Status` | Enrollment state (`Queued`, `Enrolled:<seq_id>`, `Replied`, `Booked Demo`, `Stopped`) | `prepare_apollo_batch.py` |

---

## 3. Registered Google Docs & Word Documents (`googledocs`)

| Doc Alias | Document Title | Google `document_id` / Local Path | Purpose | Status |
| :--- | :--- | :--- | :--- | :--- |
| `widad_crictier_reachout` | **Widad Crictier ReachOut** ([Open Doc](https://docs.google.com/document/d/1-xttUGe7DkEIocbvgAglXKlGqCP-DDxMDn2P3Xlcpbg/edit)) | `1-xttUGe7DkEIocbvgAglXKlGqCP-DDxMDn2P3Xlcpbg` | Outreach notes / Crictier & Sports Vector reachout document (Owner: `widad@sportsvector.co`, shared with `sales@`, `hamza@`, `saad@`) | **`READ-ONLY (ADR-007)`** |
| **`outreach_responses_tracker`** | **[Vector Academy — Sports Academies & Clubs Outreach Responses](https://docs.google.com/document/d/1XEqjEOtco_J5ooDSpxz9iXRTwq16kWbaf2SMkP3un5I/edit)** | **`1XEqjEOtco_J5ooDSpxz9iXRTwq16kWbaf2SMkP3un5I`** & [`Vector_Academy_Outreach_Responses.docx`](../data/verified_batches/Vector_Academy_Outreach_Responses.docx) | **Live Sequence Inbound Responses Dossier** (All `14` verbatim replies, redirects, OOO referrals, and auto-acknowledgements formatted in RingAssist executive layout; generated via `pipelines/composio_sync/export_outreach_responses_doc.py`) | **ACTIVE (`14` Replies Logged · Google Doc + `.docx`)** |
| `sequence_copybook` | Vector Academy — Master 6-Step Outreach Copybook | *Ready to create via Composio Google Docs* | Stores approved email templates for Football, Cricket, Padel, and Multi-Sport academies | `Ready to Create` |
| `subsidy_program_brief` | Vector Academy — Subsidy Program & Onboarding Guide | *Ready to create via Composio Google Docs* | One-pager sent to interested academy owners explaining the Vector Academy Subsidy Program | `Ready to Create` |
