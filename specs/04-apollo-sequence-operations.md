# Spec 04 — Apollo Sequence Operations & Deliverability Governance

> **Spec ID:** `SPEC-04`
> **Implementation Script:** `pipelines/apollo_sync/prepare_apollo_batch.py`
> **MCP Server:** Repo-Scoped Apollo MCP (`https://mcp.apollo.io/mcp`)
> **Registries:** [`registries/mailboxes.md`](../registries/mailboxes.md), [`registries/apollo-sequences.md`](../registries/apollo-sequences.md)

---

## 1. Pre-Enrollment Checklist (Mandatory Before Calling Apollo Enroll)

Before adding any contact to an Apollo sequence (`apollo_emailer_campaigns_add_contact_ids`), the agent **MUST** verify all 5 gates:

1. **Gate 1 — 6-Layer Verification Pass:** Contact's email has `safe_to_send == True` from `pipelines/verification/multi_layer_verifier.py`. Zero unverified or `undeliverable` emails may ever be created or enrolled.
2. **Gate 2 — Mailbox Verification:** Call `apollo_email_accounts_index` and confirm the sender mailbox ID matches an active, healthy mailbox in [`registries/mailboxes.md`](../registries/mailboxes.md).
3. **Gate 3 — Sequence Verification:** Call `apollo_emailer_campaigns_search` / `apollo_emailer_campaigns_show` and confirm the Sequence ID, step structure, and daily cap in [`registries/apollo-sequences.md`](../registries/apollo-sequences.md).
4. **Gate 4 — Account Creation & Domain Linking:** Search or create the company Account (`apollo_accounts_create` / `apollo_accounts_bulk_create`) with the academy's clean corporate domain so `{{account.name}}` resolves properly in sequence templates.
5. **Gate 5 — Contact Deduplication:** Search (`apollo_contacts_search` / `apollo_contacts_find_potential_duplicate`) before calling `apollo_contacts_create` or `apollo_contacts_bulk_create` (up to 100 contacts per bulk call).

---

## 2. Approved 2-Sequence, 6-Step Vector Academy Architecture (`ADR-008`, `ADR-009` & `ADR-010`)

Because the Apollo account has a 2-sequence limit, all **`1,322` verified `Safe To Send = TRUE` corporate leads** (`977` active commercial academies prioritized after pausing volunteer community clubs) are organized into two **6-Step (3-Thread × 2-Touch)** sequences powered by deterministic Slot Sanitization + `humanizer` / `email-marketing-bible` linting (`pipelines/apollo_sync/generate_sequence_payloads.py` & `specs/06-copywriting-humanizer-and-send-gates.md`):
- **Exclusive Sender Mailbox:** **`sales@sportsvector.co`** (`90/day` mailbox limit, `12/hr`, `300s` spacing; `55/day` per sequence, `45/day` per step). Sign-off: **`Sales Vector Team`** with physical footer `QSTP, Tech 1, Doha, Qatar · Reply "stop" to opt out.`
- **Official Product Pricing:** **`$300 / month` or `$2,000 / year`** (saves `$1,600/year`), paired with a free demo and the **Vector Academy Subsidy Program** (`https://academy.sportsvector.co/subsidy-program`).
- **Winning Low-Friction Video CTA:** *"Reply 'yes' and I'll send the 2-minute walkthrough video link."*
- **Interested-Reply Asset (Sent Immediately on Positive Reply):**
  - **Vector Academy Demo Videos Google Drive Folder:** `https://drive.google.com/drive/folders/1YKjonTeJnu6b2FtJ6VqELzwCtr0ule5i?usp=drive_link`

### Sequence 1: Brand-New Uncontacted Sports Academies (`582` Verified Leads · `6 Steps` · `55/day`)
- **Step 1 (Day 1 · `new_thread`):** Plain-prose operational question on WhatsApp group RSVPs and monthly fee spreadsheets + 2-min demo video offer (`Football`, `Padel`, `Cricket` + regional P.S.).
- **Step 2 (Day 3 · `reply_to_thread` on Step 1):** Short training-day bump showing 1-tap parent RSVPs, pitch-side mobile check-in, and roster fee badges.
- **Step 3 (Day 7 · `new_thread`):** Upfront pricing (`$300/mo` or `$2,000/yr`, saving `$1,600/yr`) + Vector Academy Subsidy Program (`https://academy.sportsvector.co/subsidy-program`).
- **Step 4 (Day 11 · `reply_to_thread` on Step 3):** 24-hour roster/fee import + QSTP, QRDI Council, Aspire Zone, and QCA/PSL institutional proof.
- **Step 5 (Day 16 · `new_thread`):** Athlete progress cards & parent retention angle (+ `Padel Connect` / `Crictier` / `Vector Vision` sport tie-in).
- **Step 6 (Day 21 · `reply_to_thread` on Step 5):** Polite 3-sentence close leaving the `"yes"` demo video offer open or checking who oversees academy operations.

### Sequence 2: Contacted-1x Follow-Up & Demo Video Offer (`740` Verified Leads · `6 Steps` · `55/day`)
- **Step 1 (Day 1 · `new_thread`, zero fake `"Re:"`):** Honest continuation referencing our earlier summer note + new Vector Academy release + 2-min walkthrough video offer.
- **Step 2 (Day 4 · `reply_to_thread` on Step 1):** Short training-day bump on 1-tap parent RSVPs, coach mobile check-in, and overdue fee visibility.
- **Step 3 (Day 8 · `new_thread`):** Upfront pricing (`$300/mo` or `$2,000/yr`) + Vector Academy Subsidy Program eligibility.
- **Step 4 (Day 12 · `reply_to_thread` on Step 3):** 24-hour white-glove roster migration + QSTP / Aspire / QCA proof.
- **Step 5 (Day 17 · `new_thread`):** Digital player progress cards & term-over-term parent retention angle.
- **Step 6 (Day 22 · `reply_to_thread` on Step 5):** Polite 3-sentence close / right-director referral check.

---

## 3. Ongoing Deliverability & Bounce Protection Loop

- **Twice-Weekly Audit (Tuesdays & Fridays):**
  1. Check Gmail via Composio MCP for any `mailer-daemon` / Delivery Status Notification bounces.
  2. Check Apollo sequence activity (`apollo_emailer_campaigns_activity_feed` / `apollo_emailer_messages_search`).
  3. Immediately stop/remove (`apollo_emailer_campaigns_remove_or_stop_contact_ids`) any contact whose domain bounces or who requests to unsubscribe.
  4. Move bounce notification clutter in Gmail to Trash while keeping all real prospect reply threads intact.
  5. Record the audit in [`memory/OUTREACH_LEDGER.md`](../memory/OUTREACH_LEDGER.md).
