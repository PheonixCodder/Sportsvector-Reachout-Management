# Spec 02 — 6-Layer Email Verification, Validation & Deliverability Stack

> **Spec ID:** `SPEC-02`
> **Implementation Script:** `pipelines/verification/multi_layer_verifier.py`
> **Local Services & APIs:** Google DoH DNS, Microsoft 365 `GetCredentialType`, Reacher (`:8081`), Truemail (`:8082`), Go Email Verifier (`:8083`), BounceBan Waterfall API, Live-Website HTML Attestation.

---

## 1. Deliverability Mandate
To protect all Vector Academy sender mailboxes registered in [`registries/mailboxes.md`](../registries/mailboxes.md), our hard bounce ceiling is **`< 2.0%`** (target **`0.0%`**). **No contact may be enrolled into any Apollo sequence unless `safe_to_send == True`.**

---

## 2. The 6-Layer Verification Waterfall

### Layer 1: Syntax, Hygiene, DNS/DoH MX, SPF/DMARC & Gateway Fingerprinting
1. **Syntax & Role-Trap Filter:**
   - Validates RFC 5322 format.
   - Blocks toxic traps: `noreply@`, `no-reply@`, `donotreply@`, `postmaster@`, `mailer-daemon@`, `abuse@`, `spam@`, `privacy@`, `datenschutz@`, `dpo@`, `gdpr@`, `legal@`, `compliance@`, `webmaster@`, `hostmaster@`, `billing@`, `hr@`, `careers@`, `jobs@`.
   - Blocks directory/OTA/tech vendor domains: `sentry.io`, `wixpress.com`, `squarespace.com`, `godaddy.com`, `example.com`.
   - Blocks fabricated first-word guessed domains (`<first-word-of-academy>.com`) that do not match the academy's verified website domain.
2. **DNS-over-HTTPS (Google DoH) MX, SPF & DMARC Check:**
   - Verifies live non-null MX records via `https://dns.google/resolve`.
   - Checks TXT records for `v=spf1` and `_dmarc.<domain>` for `v=DMARC1`.
3. **Mail Gateway Fingerprinting:**
   - Identifies `m365` (`*.mail.protection.outlook.com`), `google_workspace` (`*.aspmx.l.google.com`), `mimecast`, `proofpoint`, `barracuda`, `mailinblack`, `zoho`, or `custom_smtp`.

### Layer 2: Microsoft 365 Managed Tenant & User Enumeration (`M365-Managed`)
When Layer 1 fingerprints `gateway == "m365"`:
1. Verifies the domain is a managed M365 tenant.
2. Queries Microsoft's `https://login.microsoftonline.com/common/GetCredentialType` endpoint for the candidate email:
   - `IfExistsResult == 0`: **Definitive Mailbox Match** (`m365_exists = True`). The user account actively exists on Microsoft 365.
   - `IfExistsResult == 1`: **Definitive Non-Existent Mailbox** (`m365_exists = False`). Immediately marks `safe_to_send = False` (`undeliverable_m365_user_not_found`), saving BounceBan credits and preventing hard bounces.
   - `IfExistsResult in (5, 6)`: Tenant disables directory enumeration; passes to Layer 3–6.

### Layer 3: Reacher (`Services/reacher` at `http://localhost:8081`)
- Calls `POST http://localhost:8081/v0/check_email` when the Reacher container is active.
- Inspects `is_reachable` (`safe`, `risky`, `invalid`, `unknown`), `mx.accepts_mail`, `misc.is_disposable`, `misc.is_role_account`, and `smtp.is_catch_all`.

### Layer 4: Truemail (`Services/truemail` at `http://localhost:8082`)
- Configurable Ruby validator checking regex, MX, MX-blacklist, and SMTP `RCPT TO` status.

### Layer 5: Go Email Verifier (`Services/email-verifier` at `http://localhost:8083`)
- Calls the Go verifier service (`umuterturk/email-verifier`) for fast concurrent DNS/MX, disposable domain, catch-all detection, and SMTP probing.

### Layer 6: BounceBan Waterfall API + Zero-Cost Live-Website Attestation Fallback
1. **Primary Mode (BounceBan API when credits > 0):**
   - Calls `https://api-waterfall.bounceban.com/v1/verify/single` to resolve catch-all corporate domains and enterprise security gateways.
   - Marks `safe_to_send = True` if `not is_disposable` and (`result == "deliverable"` or (`result == "risky"` and `score >= 80`)).
   - Permanently caches results in `data/cache/bounceban_cache.json`.
2. **Automatic Zero-Cost Free Mode Fallback (when credits == 0 or `--free-mode`):**
   - Verifies non-disposable status via `disify.com`.
   - Marks `safe_to_send = True` if:
     - **Condition A (Live Website Attestation):** The exact email address literally appears in the HTML or `mailto:` links of the academy's live corporate website (`/`, `/contact`, `/about`, `/team`, `/impressum`), OR
     - **Condition B (M365 Verified User):** Layer 2 M365 Enumeration returned `IfExistsResult == 0` on a valid M365 corporate domain, OR
     - **Condition C (Non-Catch-All SMTP Verified):** Layer 3/5 local SMTP verifier confirmed `can_connect_smtp == True`, `is_deliverable == True`, and `is_catch_all == False`.
   - Any unattested synthesized guess on a catch-all or unprobed domain is marked `safe_to_send = False` (`unverified_free_mode_synthesized`).
