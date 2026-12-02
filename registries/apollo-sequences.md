# Registry: Apollo Sequences & Campaign Configurations (`registries/apollo-sequences.md`)

> **Canonical Apollo Sequence Registry:** Tracks every outbound sequence in Apollo (`https://mcp.apollo.io/mcp` via repo-scoped `vector-academy-mcp_apollo-vector-academy`), its assigned sender mailbox (`sales@sportsvector.co` exclusively per `ADR-008`), daily send cap, step count, pricing (`$300/month` or `$2,000/year`), and 5-Layer Per-Contact Personalization payload CSVs.

---

## 1. Registered Apollo Sequences for Vector Academy (2-Sequence Limit Allocation)

| Sequence Alias | Sequence Name in Apollo | Apollo `sequence_id` | Target Cohort & Sport Breakdown (`1,322` Total Verified `Safe To Send = TRUE`) | Exclusive Sender Mailbox (`registries/mailboxes.md`) | Steps & Cadence | Daily Cap | Pre-Rendered Apollo Import Payload (`data/verified_batches/`) | Status |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| **`seq1_brand_new_cold`** | **Seq 1: Vector Academy — Brand New Sports Academies (Cold 6-Step)** | **`6b02f52f9d50b10018d555e1`** | **`582` Brand-New Uncontacted Corporate Leads** (`464` Football, `58` Padel, `60` Cricket; `480` active commercial) | `primary_vector` (`sales@sportsvector.co` · `6b0175ccab5430002047ffec`) | **`6 Steps`** (3 Threads × 2 Touches: Days 1, 3, 7, 11, 16, 21) | `55 / day` (`45/step`) | [`seq1_brand_new_350_apollo_import.csv`](../data/verified_batches/seq1_brand_new_350_apollo_import.csv) | **LIVE IN APOLLO (`6-Step Humanized Copy`)** |
| **`seq2_contacted_followup`** | **Seq 2: Vector Academy — Contacted 1x Follow-Up & Demo Video Offer (6-Step)** | **`6b02f52e67a65f000c264494`** | **`740` Contacted-1x Corporate Leads** (`677` Football, `59` Padel, `4` Cricket; `497` active commercial) | `primary_vector` (`sales@sportsvector.co` · `6b0175ccab5430002047ffec`) | **`6 Steps`** (3 Threads × 2 Touches: Days 1, 4, 8, 12, 17, 22) | `55 / day` (`45/step`) | [`seq2_followup_433_apollo_import.csv`](../data/verified_batches/seq2_followup_433_apollo_import.csv) | **LIVE IN APOLLO (`6-Step Humanized Copy`)** |

---

## 2. Unified Pricing, CTA & Interested-Reply Playbook (`ADR-008`)

- **Exclusive Sender Email:** `sales@sportsvector.co` (`25/day` on Sequence 1 + `25/day` on Sequence 2 = `50/day` total). No other sender addresses are used.
- **Official Product Pricing:** **`$300 / month`** or **`$2,000 / year`** (saves `$1,600/year`), paired with a free tailored product demo and the **Vector Academy Subsidy Program** (`https://academy.sportsvector.co/subsidy-program`).
- **Winning Cold Email CTA:** *"Just reply 'yes' and I will send a short demo video straight over—no meeting needed unless you want one."*
- **Interested-Reply Asset (Sent Immediately on Positive Reply):**
  - **Vector Academy Demo Videos Google Drive Folder:** `https://drive.google.com/drive/folders/1YKjonTeJnu6b2FtJ6VqELzwCtr0ule5i?usp=drive_link`
  - Full reply script is stored in the Master Google Sheet tab **`Sequence Copybook & Reply Playbook`** (`1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw`).

---

## 3. 5-Layer Per-Contact Personalization Columns (`generate_sequence_payloads.py`)

Every row in `seq1_brand_new_350_apollo_import.csv` and `seq2_followup_433_apollo_import.csv` contains pre-rendered, contact-specific Subject and Body columns (`Step_1_Subject`, `Step_1_Body` ... `Step_5_Body`) combining:
1. **Layer 1 — Decision-Maker Name & Role:** Named Founder/Director/Head Coach salutation (`Hi Gary,`) or attested club leadership fallback (`Hi {{Company Name}} Leadership Team,`).
2. **Layer 2 — Scraped Squad & Program Highlights:** Specific programs extracted from their live website (`youth development squads and seasonal training camps`, `court bookings and coaching clinics`, etc.).
3. **Layer 3 — Website Admin Friction Hook:** Calls out WhatsApp group fragmentation, pitch-side attendance tracking, and monthly tuition collection.
4. **Layer 4 — Sport-Specific Ecosystem Pitch:**
   - **Football (`714` total: `311` Seq 1 + `403` Seq 2):** Multi-age squad scheduling (`U-8` to `U-18`), automated parent WhatsApp RSVPs, and fee tracking.
   - **Padel (`39` total: `24` Seq 1 + `15` Seq 2):** Court & clinic booking, coaching rosters, and **Padel Connect** integration.
   - **Cricket (`30` total: `15` Seq 1 + `15` Seq 2):** Academy operations + **Crictier** & **Vector Vision** credibility across QCA, PSL, PCB, and Cricket South Africa.
   - **Follow-Up Historical Anchor (`433` in Seq 2):** References the exact `First_Touch_Date` and `First_Touch_Subject` from `Widad Crictier ReachOut`.
5. **Layer 5 — Regional Bilingual & Currency P.S.:** Appends Arabic (`العربية`) + GCC currency notice for MENA leads, Spanish (`Español`) P.D. for Spain/Argentina leads, and French (`Français`) P.S. for French-speaking leads.
