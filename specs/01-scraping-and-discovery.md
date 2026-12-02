# Spec 01 — Multi-Region Sports Academy Scraping & SERP Discovery

> **Spec ID:** `SPEC-01`
> **Implementation Scripts:** `Services/google-maps-scraper-kit/scripts/scrape.py`, `pipelines/scraping/academy_maps_scraper.py`
> **Local Services Used:** Google Maps Scraper (`http://localhost:8080`), OpenSERP (`http://localhost:7000`), Antigravity Built-in Web Search (`search_web`)

---

## 1. Objective
Systematically discover and extract structured business listings for youth, commercial, club, and school **Sports Academies** across target geographies without paying per-lead database fees.

---

## 2. Target Categories & Search Matrix

### Sports Academy Verticals (`--sport`)
- **`football`:** `"football academy"`, `"soccer academy"`, `"youth football club"`, `"futsal academy"`, `"football coaching center"`
- **`cricket`:** `"cricket academy"`, `"cricket coaching center"`, `"high performance cricket academy"`, `"indoor cricket nets academy"`
- **`padel`:** `"padel academy"`, `"padel club coaching"`, `"tennis and padel academy"`, `"racquet sports academy"`
- **`basketball`:** `"basketball academy"`, `"youth basketball club"`, `"basketball training center"`
- **`multisport`:** `"sports academy"`, `"youth sports club"`, `"athletic development academy"`, `"swimming academy"`, `"gymnastics academy"`, `"martial arts academy"`

### Geographic Hubs (`--region`)
- **`qatar`:** Doha, Al Wakrah, Al Khor, Lusail, Al Rayyan
- **`uae`:** Dubai, Abu Dhabi, Sharjah, Ajman
- **`ksa`:** Riyadh, Jeddah, Dammam, Khobar
- **`mena_other`:** Kuwait City, Manama (Bahrain), Muscat (Oman), Amman (Jordan), Cairo (Egypt)
- **`uk_europe`:** London, Manchester, Birmingham, Madrid, Barcelona, Berlin, Munich, Paris, Milan
- **`oceania`:** Sydney, Melbourne, Brisbane, Perth, Auckland
- **`north_america`:** New York, Los Angeles, Dallas, Houston, Chicago, Miami, Toronto
- **`south_asia`:** Karachi, Lahore, Islamabad, Mumbai, Delhi, Bengaluru

---

## 3. Extraction Schema & Hygiene Rules

1. **Required Fields Extracted from Google Maps (`:8080`):**
   - `Company Name` (`title`)
   - `Category` (`category`)
   - `Address` (`address`)
   - `Phone` (`phone`)
   - `Website` (`website`)
   - `Direct Scraped Emails` (`emails`)
   - `Rating` (`review_rating`) & `Review Count` (`review_count`)
   - `Social Media URLs` (`--socials`: Instagram, Facebook, LinkedIn)
2. **Noise Filtering:**
   - Filter out pure retail stores (`"sports goods store"`, `"sportswear shop"`), stadiums without training programs, or unrelated businesses.
3. **Output Storage Contract:**
   - All raw scraping outputs must be written to `data/raw_maps/<region>_<sport>_<YYYY-MM-DD>.csv` and recorded in [`memory/OUTREACH_LEDGER.md`](../memory/OUTREACH_LEDGER.md).
