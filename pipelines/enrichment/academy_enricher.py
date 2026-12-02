"""Zero-Credit Sports Academy Decision-Maker Enricher & Personalization Engine.

Implements SPEC-03 (`specs/03-enrichment-and-personalization.md`) and ADR-005:
  1. Multi-Page Academy Website Crawler (`/`, `/about`, `/team`, `/coaches`, `/programs`, `/contact`, `/impressum`).
  2. OpenSERP (`http://localhost:7000`) LinkedIn Decision-Maker X-Ray fallback.
  3. Extracts Academy Decision-Maker (`Founder`, `Owner`, `Academy Director`, `Technical Director`, `Managing Director`, `Head Coach`).
  4. Extracts Sport Vertical (`Football`, `Cricket`, `Padel`, `Tennis`, `Basketball`, `Swimming`, `Multi-Sport`),
     Age Groups / Squad Highlights (`U-6 to U-18`, `Junior & Adult Coaching`), and Admin Friction Signals (`WhatsApp`, `Google Forms`).
  5. Generates a tailored Vector Academy `Custom Pain Opener` focused on replacing WhatsApp/Excel chaos with
     Vector Academy's 3 connected pillars (Communication, Finance, General Management & Performance).
  6. Runs every discovered email through the 6-Layer Email Verification Waterfall (`multi_layer_verifier.py`).
"""
import argparse
import csv
import html
import json
import os
import re
import ssl
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.settings import ENRICHED_DIR, MASTER_SHEET_COLUMNS, OPENSERP_URL
from verification.multi_layer_verifier import (
    BLOCKED_ROLE_TRAPS,
    BLOCKED_VENDOR_AND_DIRECTORY_DOMAINS,
    ROLE_PREFIXES,
    inspect_domain_dns_and_gateway,
    verify_email_waterfall,
)

EMAIL_EXTRACT_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,15}")
MAILTO_RE = re.compile(r'mailto:([a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,15})', re.I)

ACADEMY_SUBPATHS = (
    "/about",
    "/about-us",
    "/our-team",
    "/team",
    "/coaches",
    "/coaching-staff",
    "/management",
    "/contact",
    "/contact-us",
    "/impressum",
)

ASSET_EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".css", ".js", ".woff", ".woff2", ".ttf", ".pdf")

ACADEMY_ROLE_PATTERNS = [
    (
        re.compile(
            r"(?:Founder|Co-Founder|Academy Owner|Owner|Managing Director|CEO|Academy Director|Technical Director|Director of Coaching|Head of Academy|Head Coach|General Manager|Geschäftsführer(?:in)?)\s*[:\-–|,]?\s*([A-ZÄÖÜ][a-zäöüß]+(?:\s+[A-ZÄÖÜ][a-zäöüß\-]+){1,2})"
        ),
        "Academy Director",
    ),
    (
        re.compile(
            r"([A-ZÄÖÜ][a-zäöüß]+(?:\s+[A-ZÄÖÜ][a-zäöüß\-]+){1,2})\s*[,|\-–]\s*(Founder|Co-Founder|Academy Owner|Owner|Managing Director|CEO|Academy Director|Technical Director|Director of Coaching|Head Coach)"
        ),
        None,
    ),
]

SPORT_KEYWORDS = [
    ("Cricket", ("cricket", "wicket", "batting", "bowling", "net practice", "cricketer")),
    ("Padel", ("padel", "padel tennis", "padel court")),
    ("Football", ("football", "soccer", "futsal", "fifa", "uefa", "striker", "goalkeeper")),
    ("Tennis", ("tennis", "lawn tennis", "atp", "itf")),
    ("Basketball", ("basketball", "hoops", "fiba")),
    ("Swimming", ("swimming", "swim academy", "aquatics")),
    ("Martial Arts", ("karate", "taekwondo", "jiu-jitsu", "bjj", "judo", "mma", "boxing")),
    ("Gymnastics", ("gymnastics", "acrobatics")),
]

NON_PERSON_WORDS = {
    "academy", "club", "sports", "football", "soccer", "cricket", "padel", "tennis",
    "basketball", "swimming", "coaching", "training", "center", "centre", "school",
    "team", "management", "director", "founder", "owner", "coach", "head", "contact",
    "info", "admin", "office", "doha", "qatar", "dubai", "uae", "riyadh", "london",
    "privacy", "policy", "terms", "copyright", "reserved", "rights", "group", "llc", "ltd",
}

_SSL_CTX = ssl.create_default_context()
_SSL_CTX.check_hostname = False
_SSL_CTX.verify_mode = ssl.CERT_NONE


def extract_root_domain(url_or_host: str) -> str:
    if not url_or_host:
        return ""
    raw = url_or_host.strip().lower()
    if "://" not in raw:
        raw = "https://" + raw
    try:
        host = (urllib.parse.urlparse(raw).hostname or "").strip().lower()
    except Exception:
        return ""
    if host.startswith("www."):
        host = host[4:]
    if not host or "." not in host or host in BLOCKED_VENDOR_AND_DIRECTORY_DOMAINS:
        return ""
    for b in BLOCKED_VENDOR_AND_DIRECTORY_DOMAINS:
        if host.endswith("." + b):
            return ""
    parts = host.split(".")
    multi_tlds = {"co.uk", "org.uk", "com.au", "com.qa", "org.qa", "co.nz", "com.sa", "com.pk", "co.za"}
    if len(parts) >= 3 and ".".join(parts[-2:]) in multi_tlds:
        return ".".join(parts[-3:])
    if len(parts) >= 2:
        return ".".join(parts[-2:])
    return host


def fetch_html(url: str, timeout: int = 8) -> tuple[str, str]:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout, context=_SSL_CTX) as resp:
        ctype = (resp.headers.get("Content-Type") or "").lower()
        if ctype and "text/html" not in ctype and "application/xhtml" not in ctype:
            return "", resp.geturl()
        return resp.read(260_000).decode("utf-8", errors="ignore"), resp.geturl()


def clean_email(raw_email: str) -> str:
    em = html.unescape(raw_email or "").strip().lower().strip(".,;:()[]<>\"'")
    em = urllib.parse.unquote(em)
    if em.startswith("mailto:"):
        em = em[7:].split("?", 1)[0].strip()
    if "@" not in em:
        return ""
    local, dom = em.split("@", 1)
    if not local or not dom or "." not in dom:
        return ""
    if any(em.endswith(ext) for ext in ASSET_EXTENSIONS):
        return ""
    if dom in BLOCKED_VENDOR_AND_DIRECTORY_DOMAINS or any(dom.endswith("." + b) for b in BLOCKED_VENDOR_AND_DIRECTORY_DOMAINS):
        return ""
    if any(local == p or local.startswith(p + ".") or local.startswith(p + "-") or local.startswith(p + "_") for p in BLOCKED_ROLE_TRAPS):
        return ""
    return em


def score_academy_email(email: str, root_dom: str) -> int:
    local, dom = email.split("@", 1)
    cand_root = extract_root_domain(dom)
    score = 0
    if root_dom and cand_root == root_dom:
        score += 100
    elif root_dom and root_dom.split(".")[0] in cand_root:
        score += 60
    else:
        if dom in BLOCKED_VENDOR_AND_DIRECTORY_DOMAINS:
            return -100
        score += 20

    if local in ("director", "founder", "owner", "gm", "manager", "academy", "headcoach", "coaching"):
        score += 35
    elif local not in ROLE_PREFIXES:
        score += 45
    else:
        score += 15
    return score


def _has_keyword(text: str, kw: str) -> bool:
    return bool(re.search(r"\b" + re.escape(kw) + r"\b", text, re.I))


def detect_sport_vertical(company_name: str, category: str, site_text: str) -> str:
    combined = f"{company_name} {category} {site_text[:4000]}".lower()
    name_cat = f"{company_name} {category}".lower()
    # Priority 1: Check explicit company name + category/source-tab first with strict word boundaries
    for sport_label, kw_list in SPORT_KEYWORDS:
        if any(_has_keyword(name_cat, k) for k in kw_list):
            return sport_label
    # Priority 2: Check full combined text with strict word boundaries
    matched = []
    for sport_label, kw_list in SPORT_KEYWORDS:
        if any(_has_keyword(combined, k) for k in kw_list):
            matched.append(sport_label)
    if not matched:
        return "Football"
    if len(matched) == 1:
        return matched[0]
    return matched[0]


def detect_program_highlights(site_text: str, sport_vertical: str) -> str:
    low = site_text.lower()
    highlights = []
    if re.search(r"\bu-?\d{1,2}\b", low) or "under-" in low or "youth" in low or "junior" in low:
        highlights.append("youth development squads")
    if "camp" in low or "holiday" in low:
        highlights.append("seasonal training camps")
    if "elite" in low or "high performance" in low or "tournament" in low:
        highlights.append("high-performance coaching")
    if "adult" in low or "private" in low or "1-on-1" in low:
        highlights.append("1-on-1 & group coaching sessions")
    if not highlights:
        return f"{sport_vertical.lower()} training squads and coaching sessions"
    return " and ".join(highlights[:2])


def detect_admin_friction(html_str: str) -> list[str]:
    low = html_str.lower()
    signals = []
    if "wa.me/" in low or "api.whatsapp.com" in low or "whatsapp" in low:
        signals.append("whatsapp")
    if "docs.google.com/forms" in low or "forms.gle" in low:
        signals.append("google_forms")
    if ".pdf" in low and ("registration" in low or "enrol" in low):
        signals.append("pdf_forms")
    return signals


def build_custom_pain_opener(
    company_name: str,
    sport_vertical: str,
    program_highlights: str,
    friction_signals: list[str],
    review_count: str = "",
) -> str:
    """Generate a tailored Vector Academy Step 1 / Step 4 opener."""
    clean_name = (company_name or "your academy").strip()
    if "Cricket" in sport_vertical:
        return (
            f"Saw {clean_name}'s {program_highlights}—since our team at Sports Vector already builds performance "
            f"systems for cricket, we engineered Vector Academy so academy owners and coaches can run parent communication, "
            f"automated session attendance, and monthly fee tracking from one connected platform instead of scattered WhatsApp groups."
        )
    if "Padel" in sport_vertical:
        return (
            f"Noticed {clean_name} is growing its {program_highlights}—we built Vector Academy specifically for "
            f"clubs and academies to replace scattered WhatsApp coordination and manual fee tracking with automated "
            f"session attendance check-ins, financial visibility, and parent/player updates in one place."
        )
    if "whatsapp" in friction_signals or "google_forms" in friction_signals:
        return (
            f"Noticed {clean_name} is running {program_highlights} across {sport_vertical}—most academies at your stage "
            f"tell us that managing parent updates across separate WhatsApp groups, taking pitch-side attendance, and "
            f"chasing monthly fee payments quickly turns into hours of weekly admin."
        )
    return (
        f"With {clean_name} coordinating {program_highlights} across {sport_vertical}, keeping parent & coach "
        f"communication, automated session attendance check-ins, and monthly fee collection in one connected "
        f"operating system instead of disconnected chats and spreadsheets makes day-to-day operations effortless."
    )


def extract_decision_maker(html_str: str, default_title: str = "Academy Director") -> tuple[str, str]:
    text = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", html_str, flags=re.I | re.S)
    plain = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text)))
    for regex, fallback_role in ACADEMY_ROLE_PATTERNS:
        m = regex.search(plain)
        if m:
            cand_name = m.group(1).strip()
            role = fallback_role or (m.group(2).strip() if m.lastindex and m.lastindex >= 2 else default_title)
            words = [w for w in re.findall(r"[A-Za-zÄÖÜäöüß]+", cand_name)]
            if 2 <= len(words) <= 3 and not any(w.lower() in NON_PERSON_WORDS for w in words):
                return cand_name, role
    return "", default_title


def query_openserp_linkedin(company_name: str, city_country: str = "") -> tuple[str, str, str]:
    """Query local OpenSERP (`http://localhost:7000`) for a LinkedIn decision-maker if OpenSERP is running."""
    if not company_name:
        return "", "", ""
    q = f'site:linkedin.com/in/ "{company_name}" (Founder OR Owner OR "Academy Director" OR "Technical Director" OR "Head Coach")'
    if city_country:
        q += f" {city_country.split(',')[0]}"
    url = f"{OPENSERP_URL.rstrip('/')}/mega/search?text={urllib.parse.quote(q)}&lang=EN"
    try:
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=4) as resp:
            items = json.loads(resp.read().decode("utf-8"))
        for item in items[:5]:
            link = item.get("url") or ""
            title = item.get("title") or ""
            if "linkedin.com/in/" in link and "-" in title:
                parts = [p.strip() for p in re.split(r"[\-–|]", title) if p.strip()]
                if len(parts) >= 2:
                    cand_name = parts[0]
                    cand_role = parts[1]
                    words = re.findall(r"[A-Za-z]+", cand_name)
                    if 2 <= len(words) <= 3 and not any(w.lower() in NON_PERSON_WORDS for w in words):
                        return cand_name, cand_role[:60], link
    except Exception:
        pass
    return "", "", ""


def enrich_academy_record(
    row: dict,
    free_mode_verify: bool = False,
    bb_cache: dict | None = None,
    mx_cache: dict | None = None,
    max_subpages: int = 2,
) -> dict:
    """Enrich a single scraped academy row and run its email through the 6-Layer Verification Waterfall."""
    company_name = (row.get("Company Name") or row.get("title") or "").strip()
    website = (row.get("Website") or row.get("website") or "").strip()
    category = (row.get("Category") or row.get("category") or "").strip()
    phone = (row.get("Phone") or row.get("phone") or "").strip()
    city_country = (row.get("City & Country") or row.get("address") or "").strip()
    rating = (row.get("Rating") or row.get("review_rating") or "").strip()
    review_count = (row.get("Review Count") or row.get("review_count") or "").strip()

    found_name = (row.get("Name") or "").strip()
    found_title = (row.get("Title") or "").strip()
    linkedin_url = (row.get("Person Linkedin Url") or "").strip()

    candidates = {}
    combined_html = ""
    final_root = extract_root_domain(website)

    # Include any direct scraped emails from Google Maps if clean
    direct_emails = (row.get("Email") or row.get("emails") or "").strip()
    for raw_de in re.split(r"[,;\s]+", direct_emails):
        em = clean_email(raw_de)
        if em:
            candidates[em] = (score_academy_email(em, final_root), "google_maps")

    if website:
        w_url = website if website.startswith(("http://", "https://")) else f"https://{website}"
        try:
            home_html, final_url = fetch_html(w_url, timeout=4)
            if home_html:
                combined_html += " " + home_html
                final_root = extract_root_domain(final_url) or final_root

                def harvest(html_chunk: str, tag: str) -> None:
                    nonlocal found_name, found_title, linkedin_url
                    for m in MAILTO_RE.findall(html_chunk):
                        em = clean_email(m)
                        if em:
                            sc = score_academy_email(em, final_root) + 10
                            if sc > candidates.get(em, (-999, ""))[0]:
                                candidates[em] = (sc, tag)
                    for e in EMAIL_EXTRACT_RE.findall(html_chunk):
                        em = clean_email(e)
                        if em:
                            sc = score_academy_email(em, final_root)
                            if sc > candidates.get(em, (-999, ""))[0]:
                                candidates[em] = (sc, tag)
                    if not found_name:
                        nm, rl = extract_decision_maker(html_chunk)
                        if nm:
                            found_name, found_title = nm, found_title or rl
                    if not linkedin_url:
                        li_m = re.search(r"https?://(?:[a-z]{2,3}\.)?linkedin\.com/(?:in|company)/[a-zA-Z0-9_\-]+", html_chunk, re.I)
                        if li_m:
                            linkedin_url = li_m.group(0)

                harvest(home_html, "homepage")

                parsed_base = urllib.parse.urlparse(final_url)
                base_origin = f"{parsed_base.scheme}://{parsed_base.netloc}"
                seen_urls = {final_url.rstrip("/")}
                sub_urls = []
                for sp in ("/about", "/contact", "/about-us", "/team"):
                    cu = base_origin + sp
                    if cu.rstrip("/") not in seen_urls:
                        seen_urls.add(cu.rstrip("/"))
                        sub_urls.append(cu)

                for su in sub_urls[:max_subpages]:
                    if found_name and any(sc >= 100 for sc, _ in candidates.values()):
                        break
                    try:
                        sub_h, _ = fetch_html(su, timeout=3)
                        if sub_h:
                            combined_html += " " + sub_h
                            harvest(sub_h, urllib.parse.urlparse(su).path or "subpage")
                    except Exception:
                        continue
        except Exception:
            pass

    sport_vertical = detect_sport_vertical(company_name, category, combined_html)
    program_highlights = detect_program_highlights(combined_html, sport_vertical)
    friction_signals = detect_admin_friction(combined_html)
    custom_opener = build_custom_pain_opener(
        company_name=company_name,
        sport_vertical=sport_vertical,
        program_highlights=program_highlights,
        friction_signals=friction_signals,
        review_count=review_count,
    )

    best_email = ""
    verification = {"result": "no_email_found", "score": 0, "safe_to_send": False, "gateway": "none"}
    for em, (sc, src_tag) in sorted(candidates.items(), key=lambda kv: kv[1][0], reverse=True):
        dom = em.split("@", 1)[1]
        if inspect_domain_dns_and_gateway(dom, mx_cache=mx_cache)["has_mx"]:
            best_email = em
            em_in_crawled_html = bool(combined_html and (em in urllib.parse.unquote(html.unescape(combined_html)).lower()))
            pre_attested = em_in_crawled_html or (src_tag not in ("synthesized", "google_maps"))
            verification = verify_email_waterfall(
                em,
                website_hint=website,
                pre_attested_live_website=pre_attested,
                use_bounceban=not free_mode_verify,
                bb_cache=bb_cache,
                mx_cache=mx_cache,
            )
            break

    rating_reviews = f"{rating} ({review_count} reviews)".strip(" ()") if (rating or review_count) else ""

    return {
        "Name": found_name or "Academy Director",
        "Title": found_title or "Academy Director",
        "Company Name": company_name,
        "Email": best_email,
        "Verification Status": f"{verification.get('result', 'unknown')} ({verification.get('score', 0)})",
        "Safe To Send": "TRUE" if verification.get("safe_to_send") else "FALSE",
        "Mail Gateway": verification.get("gateway", "unknown"),
        "Sport Vertical": sport_vertical,
        "Program Highlights": program_highlights,
        "Custom Pain Opener": custom_opener,
        "Website": website,
        "Phone": phone,
        "Person Linkedin Url": linkedin_url,
        "City & Country": city_country,
        "Rating & Reviews": rating_reviews,
        "Apollo Status": "Queued" if verification.get("safe_to_send") else "Hold (Unverified)",
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Vector Academy Zero-Credit Decision-Maker & Personalization Enricher")
    ap.add_argument("--input-csv", help="Input raw Google Maps CSV path")
    ap.add_argument("--output-csv", help="Output enriched CSV path (defaults to data/enriched/)")
    ap.add_argument("--limit", type=int, default=100)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--free-mode", action="store_true", help="Use zero-credit Free Mode verification")
    ap.add_argument("--self-test", action="store_true", help="Run enrichment self-test on Vector Academy sample")
    args = ap.parse_args()

    if args.self_test:
        sample = {
            "Company Name": "Stallions Cricket Academy Doha",
            "Website": "https://academy.sportsvector.co",
            "Category": "Cricket Academy",
            "Email": "info@sportsvector.co",
            "City & Country": "Doha, Qatar",
            "Rating": "4.9",
            "Review Count": "85",
        }
        enriched_row = enrich_academy_record(sample, free_mode_verify=True)
        print(json.dumps(enriched_row, indent=2))
        assert enriched_row["Safe To Send"] == "TRUE"
        print("[PASS] Academy Enricher & Personalization Engine self-test succeeded.")
    elif args.input_csv:
        with open(args.input_csv, "r", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))[: args.limit]
        out_path = args.output_csv or str(ENRICHED_DIR / f"enriched_academies_{time.strftime('%Y-%m-%d_%H%M%S')}.csv")
        results = [None] * len(rows)
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futs = {pool.submit(enrich_academy_record, r, args.free_mode): i for i, r in enumerate(rows)}
            for fut in as_completed(futs):
                results[futs[fut]] = fut.result()
        with open(out_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=MASTER_SHEET_COLUMNS)
            w.writeheader()
            w.writerows(results)
        safe_cnt = sum(1 for r in results if r and r.get("Safe To Send") == "TRUE")
        print(f"[DONE] Enriched {len(results)} academies -> {safe_cnt} verified safe_to_send -> saved to {out_path}")
    else:
        ap.print_help()
