# Spec 03 — Zero-Credit Decision-Maker Enrichment & AI Personalization

> **Spec ID:** `SPEC-03`
> **Implementation Script:** `pipelines/enrichment/academy_enricher.py`
> **Services Used:** Direct Multi-Page Academy Website Crawler + OpenSERP (`http://localhost:7000`) + Antigravity Built-in Web Search

---

## 1. Objective
Because Apollo's free/basic plans restrict credit-based contact enrichment, we enrich every scraped sports academy at **zero credit cost** with:
1. Verified Decision-Maker Name & Leadership Title
2. Verified Corporate Email Address (or verified academy leadership inbox)
3. LinkedIn Profile URL (when discoverable via website or OpenSERP)
4. Academy Operational Metadata (`Sport Vertical`, `Age Groups / Squads`, `Admin Friction Signals`)
5. Tailored Vector Academy Pain-Point Opener (`Custom Pain Opener`)

---

## 2. Decision-Maker Discovery Hierarchy

For every sports academy row, `pipelines/enrichment/academy_enricher.py` searches for decision-makers in this priority order:
1. **Tier 1 (Economic Buyers):** `Founder`, `Co-Founder`, `Owner`, `Academy Owner`, `Managing Director`, `CEO`, `President`, `Chairman`, `Managing Partner`
2. **Tier 2 (Academy & Technical Leadership):** `Academy Director`, `Technical Director`, `Director of Coaching`, `Head of Academy`, `Director of Athletics`, `General Manager`, `Operations Manager`, `Center Manager`
3. **Tier 3 (Coaching Leadership):** `Head Coach`, `Chief Coach`, `Master Coach`, `Lead Coach`

### Discovery Channels
- **Channel A — Live Website Crawl:** Crawls homepage + `/about`, `/about-us`, `/our-team`, `/team`, `/coaches`, `/coaching-staff`, `/management`, `/contact`, `/contact-us`, `/impressum`.
- **Channel B — OpenSERP LinkedIn X-Ray (`http://localhost:7000`):** Queries `site:linkedin.com/in/ "<Academy Name>" ("Founder" OR "Owner" OR "Academy Director" OR "Technical Director" OR "Managing Director" OR "Head Coach")`.
- **Channel C — Email Local-Part Inference:** If a verified corporate email on the site follows `firstname.lastname@academy-domain.com` (human tokens only, never role/venue tokens), infers the Title-Cased Name.

---

## 3. Custom Personalization Variables for Vector Academy

Every enriched academy record receives the following personalization columns:

1. **`Sport Vertical`:** Detected from the academy name, Google Maps category, and website content (`Football`, `Cricket`, `Padel`, `Tennis`, `Basketball`, `Swimming`, `Martial Arts`, `Gymnastics`, or `Multi-Sport`).
2. **`Program Highlights`:** Extracted age groups or program structure (e.g., `U-6 to U-18 youth development squads`, `junior & adult coaching clinics`, `holiday camps & elite training`).
3. **`Admin Friction Signal`:** Detects whether the website currently uses WhatsApp links (`wa.me`, `api.whatsapp.com`), Google Forms (`forms.gle`, `docs.google.com/forms`), or manual inquiry forms for registration/attendance.
4. **`Custom Pain Opener` (Used in Sequence Steps):**
   - **Template Type A (WhatsApp / Manual Registration Detected):**
     > *"Noticed {{company_name}} is running {{program_highlight}} across {{sport_vertical}}—most growing academies at your stage tell us that coordinating parent updates across separate WhatsApp groups, taking field-side attendance, and chasing monthly fee payments quickly turns into hours of weekly admin."*
   - **Template Type B (High-Volume / Multi-Squad Academy):**
     > *"With {{company_name}} managing {{program_highlight}} and building a strong reputation ({{review_count}}+ local reviews), keeping parent communication, session attendance check-ins, and monthly fee collection in one connected system instead of scattered chats and spreadsheets makes a huge difference."*
   - **Template Type C (Cricket / Padel Deep-Tech Ecosystem Hook):**
     > *"Saw the training setup at {{company_name}}—since our team at Sports Vector already builds performance systems for {{sport_vertical}}, we built Vector Academy specifically so academy owners and coaches can run parent communication, automated attendance, and monthly fee tracking from one connected operating system."*
