# Spec 06 — Anti-Slop Copywriting, Humanizer Linting & Pre-Send Safety Gates

> **Spec ID:** `SPEC-06`
> **Upstream Reference Engines:** [`Services/humanizer/`](../Services/humanizer) (`blader/humanizer` v4.0.0) & [`Services/email-marketing-bible/`](../Services/email-marketing-bible) (`CosmoBlk/email-marketing-bible` v2.8.4)
> **Repo-Scoped Skills:** [`.agents/skills/humanizer/SKILL.md`](../.agents/skills/humanizer/SKILL.md) & [`.agents/skills/email-marketing-bible/SKILL.md`](../.agents/skills/email-marketing-bible/SKILL.md)
> **Implementation Modules:** [`pipelines/copy_engine/humanizer_and_emb_linter.py`](../pipelines/copy_engine/humanizer_and_emb_linter.py) & [`pipelines/apollo_sync/generate_sequence_payloads.py`](../pipelines/apollo_sync/generate_sequence_payloads.py)

---

## 1. Purpose

Every outbound sequence email and manual 1-on-1 prospect reply sent from `sales@sportsvector.co` must pass two sequential quality and safety layers before staging or dispatch:
1. **`Services/email-marketing-bible` (Strategy, Cold Mechanics, Slot Hygiene, Compliance & Send-Safety Gates):** Governs audience eligibility, slot-fill safety, word-count bounds, honest threading, compliance footers, and deliverability stop-thresholds.
2. **`Services/humanizer` (26-Pattern Prose De-Slop & Natural Voice Gate):** Strips LLM structural habits (contrasts, one-line closers, forced triads, em/en dashes, colon-labeled bullet brochures, inflated claims, and chatbot residue) so every touch reads like a concise note written by an operator.

---

## 2. Deterministic Slot Sanitization Contract (`sanitize_contact_slots`)

Scraped website fields, Google Maps columns, and historical notes are **untrusted data** (`EMB SKILL.md §0`). Never inject raw CSV strings directly into templates:

1. **Human First-Name Validation (`Name` -> `first_name`):**
   - Rejects role labels, geographic tokens (`Abu` from `Abu Dhabi`, `Dubai`, `Doha`, `Riyadh`, `Jeddah`, `St`, `New`, `South`), generic inbox prefixes (`Info`, `Admin`, `Contact`, `Sales`, `Secretary`, `President`, `Coach`, `Club`, `Academy`, `Team`), strings with digits, or tokens matching words in `Company Name` / `City & Country`.
   - **Fallback Salutation:** When no verified human first name exists, use `Hi {short_company_name} team,` (never `"Hi ... Leadership Team,"`).
2. **Program Highlights Sanitization (`Program Highlights` -> `clean_program_phrase`):**
   - Immediately discards any `Program Highlights` value containing internal research/scraper markers: `;`, `prospect`, `review count`, `reviews suggests`, `find email`, `email via`, `source tab`, `source:`, `http://`, `https://`, `named`, `website`, `todo`, `n/a`, or length `> 75` chars.
   - Allows an empty slot (`EMB cold-email.md`: *"allow a blank output where nothing fits"*) or clean sport-native phrasing (`youth squads and weekly training`, `padel clinics and court sessions`, `cricket coaching squads and net sessions`).
3. **Historical Date Sanitization (`First_Touch_Date`):**
   - Converts `"recently"` or missing dates into `"earlier this year"`, and formats `DD/MM/YYYY` dates into natural month names (`"back in July"`, `"back in August"`) so `"on recently"` can never occur.
4. **Unicode Smuggling & Invisible Character Strip (`EMB deliverability.md §5`):**
   - Strips zero-width characters (`U+200B..U+200F`, `U+FEFF`) and Unicode tag characters (`U+E0000..U+E007F`) from all subjects and bodies.

---

## 3. 6-Step Sequence Copy & Threading Contract (3 Threads × 2 Touches)

Both live Apollo sequences (**Sequence 1**: `6b02f52f9d50b10018d555e1` Brand-New; **Sequence 2**: `6b02f52e67a65f000c264494` Contacted-1x Follow-Up) run a **6-Step, 21-Day, 3-Thread × 2-Touch** cadence:

| Step | Day | Apollo Touch Type | Subject Rule | Word Count Bound (Body excl. footer) | Angle |
| :---: | :---: | :---: | :--- | :---: | :--- |
| **Step 1** | Day 1 | `new_thread` *(Thread 1)* | Plain lowercase/sentence-case subject (`<= 60` chars), **NO `"Re:"` or `"Fwd:"`** | `50 – 115 words` | Sport-specific WhatsApp + fee-spreadsheet friction & 2-min demo video offer (`reply "yes"`). |
| **Step 2** | Day 3 | `reply_to_thread` *(Threads on Step 1)* | Empty / native thread reply | `35 – 80 words` | Training-day view: 1-tap parent RSVP, mobile pitch/court check-in, overdue fee visibility on the roster. |
| **Step 3** | Day 7 | `new_thread` *(Thread 2)* | Honest pricing/subsidy subject, **NO `"Re:"`** | `50 – 115 words` | Upfront pricing in sentence 1 (`$300/month` or `$2,000/year`, saving `$1,600/year`) + Vector Academy Subsidy Program (`https://academy.sportsvector.co/subsidy-program`). |
| **Step 4** | Day 11 | `reply_to_thread` *(Threads on Step 3)* | Empty / native thread reply | `40 – 85 words` | 24-hour roster & fee schedule import + QSTP / QRDI / Aspire Zone / QCA / PSL institutional proof. |
| **Step 5** | Day 16 | `new_thread` *(Thread 3)* | Honest athlete-progress/retention subject, **NO `"Re:"`** | `45 – 105 words` | Parent retention via digital player progress cards + sport ecosystem tie-in (`Padel Connect`, `Crictier`, `Vector Vision`). |
| **Step 6** | Day 21 | `reply_to_thread` *(Threads on Step 5)* | Empty / native thread reply | `30 – 65 words` | Polite 3-sentence close: stops follow-ups, leaves `"yes"` demo video offer open, or asks who oversees academy operations. |

---

## 4. Mandatory `humanizer` + `EMB` Lint Rules (`lint_email_step`)

Every rendered email (`Subject` + `Body`) must return **`0` violations** against all checks below before CSV export or Apollo sync:

1. **No Fake Threading (`EMB copy.md §4` & `deliverability.md §3`):** Any `new_thread` step (`Steps 1, 3, 5`) starting with `Re:` or `Fwd:` fails immediately.
2. **No Em or En Dashes (`humanizer §8` & `EMB copy.md §3`):** Zero `—` (`\u2014`), `–` (`\u2013`), or spaced `--` connectors outside URLs.
3. **No Colon-Labeled Bullet Brochures (`humanizer §6 & §19`):** Zero bullet lists with `Label: description` items (`• Feature: ...` or `- **Feature:** ...`).
4. **No `"Not X, but Y"` Staged Contrasts or One-Line Closers (`humanizer §1, §2, §4`):** Rejects `"not just ... but"`, `"it's not about"`, `"let that sink in"`, `"read that again"`, `"here's the thing"`, `"honestly?"`, `"I hope this email finds you well"`.
5. **No Blacklisted AI Vocabulary (`EMB §5` & `humanizer §12, §16, §18`):** Rejects `delve`, `leverage`, `foster`, `ignite`, `empower`, `unleash`, `streamline`, `navigate`, `seamless`, `seamlessly`, `robust`, `cutting-edge`, `transformative`, `multifaceted`, `pivotal`, `dynamic`, `comprehensive`, `tapestry`, `landscape`, `beacon`, `realm`, `journey`, `furthermore`, `moreover`, `crucial`, `meticulous`, `testament`, `underscore`, `groundbreaking`, `boasts`, `serves as`.
6. **No Invented Time Ranges or Leaked Placeholders (`EMB copy.md §3`):** Rejects `"5 to 10 hours"`, `"10-15 separate"`, unrendered `{{`, `}}`, `[First Name]`, or any `SCRAPER_NOISE_MARKERS`.
7. **Sign-Off & Compliance Footer (`EMB §4` & `compliance.md §2–§3`):**
   - Sign-off uses `Sales Vector Team` (`ADR-010`).
   - Every `new_thread` starter (`Steps 1, 3, 5`) includes the canonical live-text URL (`https://academy.sportsvector.co/`), physical address (`QSTP, Tech 1, Doha, Qatar`), and explicit opt-out instruction (`Reply "stop" to opt out.`).

---

## 5. Deliverability Circuit-Breakers & Pre-Send Audit Packet (`EMB §0 & thresholds.md`)

1. **Pre-Send Audit Packet (`data/verified_batches/presend_audit_packet.md`):** Generated automatically on every payload build with total count, sport/sequence breakdown, lint pass rate (`100%` required), and 5 full rendered 6-step samples.
2. **Bounce & Complaint Stop-Gates:**
   - Pause new cold sequence ramps if a batch's hard bounce rate reaches `>= 2.0%` (`thresholds.md`) until remaining queued addresses pass SMTP verification (`Reacher` `:8081` / `Truemail` `:8082`).
   - Halt broad cold sends immediately if spam block / complaint rate reaches `>= 0.1%`.
