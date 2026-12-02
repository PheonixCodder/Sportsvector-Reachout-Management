"""Option 2 Deep Decision-Maker Enrichment & Generic-Email Upgrade Runner.

Targets all `info@`, `contact@`, `admin@`, `hello@`, `office@`, `support@`, `tickets@`, `customerservice@`
generic emails across the 783 verified leads (and checks if any can be upgraded to a named
Founder / Academy Director / Technical Director / Head Coach + personal or leadership email):
  1. Deep-crawls up to 10 internal leadership/staff/coaching/contact pages on each academy's website
     (`/about`, `/about-us`, `/our-team`, `/team`, `/coaches`, `/coaching-staff`, `/staff`, `/management`,
     `/board`, `/directors`, `/contact`, `/contact-us`, `/impressum`) + dynamically discovered navigation
     links matching `(team|coach|staff|about|contact|director|leadership|management|board)`.
  2. Extracts all human decision-maker names & titles (`Founder`, `Co-Founder`, `Owner`, `Academy Director`,
     `Technical Director`, `Director of Coaching`, `Managing Director`, `CEO`, `President`, `Head Coach`,
     `General Manager`, `Club Secretary`) using expanded HTML & structured-text patterns.
  3. Extracts any direct personal or leadership email published on those inner pages (`firstname@`,
     `first.last@`, `director@`, `academy@`, `president@`, `gm@`).
  4. For Microsoft 365 (`m365`) managed domains where a decision-maker's name is found (from the sheet
     or deep website crawl), probes Microsoft's passive non-bouncing `GetCredentialType` endpoint
     (`IfExistsResult == 0`) for `firstname@domain`, `first.last@domain`, and `flast@domain` to upgrade
     `info@domain` to the decision-maker's verified 100% deliverable personal M365 inbox!
  5. Replaces low-intent fan/helpdesk prefixes (`tickets@`, `ticketing@`, `customerservice@`) if a better
     academy/coaching/leadership address exists on the site, and updates the Master Google Sheet
     (`1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw`) and both Apollo sequence import CSVs.
"""
import csv
import html
import json
import os
import re
import sys
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from apollo_sync.generate_sequence_payloads import run_sequence_payload_generation
from config.settings import CACHE_DIR, ENRICHED_DIR, MASTER_SHEET_COLUMNS
from enrichment.academy_enricher import (
    EMAIL_EXTRACT_RE,
    MAILTO_RE,
    NON_PERSON_WORDS,
    clean_email,
    extract_decision_maker,
    extract_root_domain,
    fetch_html,
    score_academy_email,
)
from verification.multi_layer_verifier import (
    BOUNCEBAN_CACHE_PATH,
    MX_CACHE_PATH,
    ROLE_PREFIXES,
    check_m365_tenant_and_mailbox,
    inspect_domain_dns_and_gateway,
    load_json_cache,
    save_json_cache,
    verify_email_waterfall,
)

GENERIC_PREFIXES = {
    "info", "contact", "admin", "office", "hello", "enquiries", "inquiries",
    "reception", "mail", "general", "support", "help", "customerservice",
    "tickets", "ticketing", "membership", "shop", "store", "media", "press",
}

LOW_INTENT_PREFIXES = {"tickets", "ticketing", "customerservice", "shop", "store", "merchandise"}

DEEP_SUBPATHS = (
    "/about",
    "/about-us",
    "/our-team",
    "/team",
    "/coaches",
    "/coaching-staff",
    "/staff",
    "/management",
    "/leadership",
    "/board",
    "/directors",
    "/committee",
    "/contact",
    "/contact-us",
    "/impressum",
)

NAV_LINK_RE = re.compile(
    r'href=["\']([^"\'#]+(?:about|team|coach|staff|manage|director|leader|board|committee|contact|who-we-are|people|club)[^"\'#]*)["\']',
    re.I,
)

EXPANDED_PERSON_ROLE_PATTERNS = [
    re.compile(
        r"([A-Z][a-z]{2,15}\s+[A-Z][a-z\-]{2,18})\s*(?:[\-–—|,:•]|\s+is\s+(?:the\s+|our\s+)?)\s*"
        r"(Founder|Co-Founder|Academy Owner|Owner|Managing Director|CEO|Chief Executive Officer|"
        r"Academy Director|Technical Director|Director of Coaching|Director of Football|Sporting Director|"
        r"Head of Academy|Head Coach|General Manager|Club President|President|Chairman|Director of Operations)"
    ),
    re.compile(
        r"(Founder|Co-Founder|Academy Owner|Owner|Managing Director|CEO|Chief Executive Officer|"
        r"Academy Director|Technical Director|Director of Coaching|Director of Football|Sporting Director|"
        r"Head of Academy|Head Coach|General Manager|Club President|President|Chairman|Director of Operations)"
        r"\s*[:\-–—|,•]\s*([A-Z][a-z]{2,15}\s+[A-Z][a-z\-]{2,18})"
    ),
]

EXTRA_STOP_WORDS = NON_PERSON_WORDS | {
    "our", "the", "and", "for", "with", "from", "welcome", "home", "read", "more", "view", "profile",
    "meet", "join", "news", "events", "camps", "clinics", "junior", "senior", "womens", "mens",
    "premier", "league", "division", "national", "international", "regional", "state", "county",
    "association", "federation", "council", "foundation", "community", "program", "programme",
    "development", "performance", "athletic", "athletics", "fitness", "arena", "stadium", "park",
    "field", "fields", "court", "courts", "pitch", "turf", "indoor", "outdoor", "global", "world",
    "first", "second", "third", "next", "new", "old", "best", "top", "pro", "elite", "select",
    "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
    "january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december",
}


def is_valid_human_name(cand_name: str) -> bool:
    if not cand_name:
        return False
    words = re.findall(r"[A-Za-zÄÖÜäöüß\-]+", cand_name.strip())
    if not (2 <= len(words) <= 3):
        return False
    for w in words:
        wl = w.lower().strip("-")
        if len(wl) < 2 or wl in EXTRA_STOP_WORDS:
            return False
        if not w[0].isupper():
            return False
    return True


def extract_deep_decision_maker(html_str: str) -> tuple[str, str]:
    nm, rl = extract_decision_maker(html_str)
    if nm and is_valid_human_name(nm):
        return nm, rl

    cleaned = re.sub(r"<(script|style|noscript|svg)\b[^>]*>.*?</\1>", " ", html_str, flags=re.I | re.S)
    # Replace block tags with pipe delimiter so adjacent headings and role titles stay separated cleanly
    block_sep = re.sub(r"</?(?:h[1-6]|p|div|li|td|th|tr|span|strong|b|em|br)\b[^>]*>", " | ", cleaned, flags=re.I)
    plain = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", block_sep)))

    for idx, pat in enumerate(EXPANDED_PERSON_ROLE_PATTERNS):
        for m in pat.finditer(plain):
            if idx == 0:
                c_name, c_role = m.group(1).strip(), m.group(2).strip()
            else:
                c_role, c_name = m.group(1).strip(), m.group(2).strip()
            if is_valid_human_name(c_name):
                return c_name, c_role
    return "", ""


def infer_name_from_personal_email(email: str) -> str:
    """If an email on the website is `john.smith@domain.com`, infer `John Smith` if both tokens look like names."""
    local = email.split("@", 1)[0].lower()
    if local in GENERIC_PREFIXES or local in ROLE_PREFIXES:
        return ""
    for sep in (".", "_", "-"):
        if sep in local:
            parts = [p for p in local.split(sep) if p.isalpha() and len(p) >= 3]
            if len(parts) == 2:
                cand = f"{parts[0].capitalize()} {parts[1].capitalize()}"
                if is_valid_human_name(cand):
                    return cand
    return ""


def score_upgrade_email(email: str, root_dom: str) -> int:
    local, dom = email.split("@", 1)
    cand_root = extract_root_domain(dom)
    if root_dom and cand_root != root_dom and root_dom.split(".")[0] not in cand_root:
        return -100
    if local in LOW_INTENT_PREFIXES:
        return -50
    if local not in GENERIC_PREFIXES and local not in ROLE_PREFIXES and not any(ch.isdigit() for ch in local):
        # Personal email (e.g. gary@, john.smith@)
        return 200 if ("." in local or len(local) >= 3) else 120
    if local in ("founder", "owner", "ceo", "director", "president", "chairman", "gm", "manager", "headcoach", "technicaldirector", "coaching", "academy", "secretary", "operations", "registrar"):
        # Leadership / specific role inbox
        return 140
    if local in ("info", "contact", "admin", "hello", "office", "enquiries", "inquiries"):
        return 60
    return 40


def generate_m365_personal_candidates(full_name: str, domain: str) -> list[str]:
    if not full_name or not domain or not is_valid_human_name(full_name):
        return []
    parts = [re.sub(r"[^a-z]", "", w.lower()) for w in full_name.split() if re.sub(r"[^a-z]", "", w.lower())]
    if len(parts) < 2:
        return []
    first, last = parts[0], parts[-1]
    return [
        f"{first}@{domain}",
        f"{first}.{last}@{domain}",
        f"{first[0]}{last}@{domain}",
    ]


def upgrade_single_generic_lead(row: dict, bb_cache: dict, mx_cache: dict) -> tuple[dict, dict]:
    """Attempt to upgrade a generic-email lead with a verified Named Decision-Maker and/or Personal/Leadership Email."""
    orig_email = (row.get("Email") or "").strip().lower()
    orig_local, orig_dom = orig_email.split("@", 1) if "@" in orig_email else ("", "")
    orig_name = (row.get("Name") or "").strip()
    orig_title = (row.get("Title") or "").strip()
    website = (row.get("Website") or "").strip()
    gateway = (row.get("Mail Gateway") or "").strip()

    has_orig_human = is_valid_human_name(orig_name)
    found_name = orig_name if has_orig_human else ""
    found_title = orig_title if (orig_title and orig_title != "Academy Director") else "Academy Director"
    found_linkedin = (row.get("Person Linkedin Url") or "").strip()

    root_dom = extract_root_domain(website) or extract_root_domain(orig_dom)
    discovered_emails: dict[str, int] = {orig_email: score_upgrade_email(orig_email, root_dom)}
    combined_html = ""

    # 1. Deep Crawl Website (Homepage + Dynamic Nav Links + Deep Subpaths)
    base_url = website if website else (f"https://{orig_dom}" if orig_dom else "")
    if base_url:
        if not base_url.startswith(("http://", "https://")):
            base_url = "https://" + base_url
        try:
            home_html, final_url = fetch_html(base_url, timeout=5)
            if home_html:
                combined_html += " " + home_html
                parsed = urllib.parse.urlparse(final_url)
                origin = f"{parsed.scheme}://{parsed.netloc}"
                root_dom = extract_root_domain(final_url) or root_dom

                def harvest_chunk(h_chunk: str) -> None:
                    nonlocal found_name, found_title, found_linkedin
                    for raw_m in MAILTO_RE.findall(h_chunk) + EMAIL_EXTRACT_RE.findall(h_chunk):
                        em = clean_email(raw_m)
                        if em:
                            sc = score_upgrade_email(em, root_dom)
                            if sc > discovered_emails.get(em, -999):
                                discovered_emails[em] = sc
                    if not found_name:
                        nm, rl = extract_deep_decision_maker(h_chunk)
                        if nm:
                            found_name = nm
                            if rl:
                                found_title = rl
                    if not found_linkedin:
                        li_m = re.search(r"https?://(?:[a-z]{2,3}\.)?linkedin\.com/(?:in|company)/[a-zA-Z0-9_\-]+", h_chunk, re.I)
                        if li_m:
                            found_linkedin = li_m.group(0)

                harvest_chunk(home_html)

                # Collect internal links matching leadership/about/team/coach/contact
                candidate_urls = []
                seen_paths = {parsed.path.rstrip("/") or "/"}
                for raw_href in NAV_LINK_RE.findall(home_html):
                    full_u = urllib.parse.urljoin(final_url, html.unescape(raw_href))
                    pu = urllib.parse.urlparse(full_u)
                    if pu.netloc == parsed.netloc and pu.path.rstrip("/") not in seen_paths:
                        seen_paths.add(pu.path.rstrip("/"))
                        candidate_urls.append(f"{origin}{pu.path}")

                for sp in DEEP_SUBPATHS:
                    if sp.rstrip("/") not in seen_paths:
                        seen_paths.add(sp.rstrip("/"))
                        candidate_urls.append(f"{origin}{sp}")

                for su in candidate_urls[:7]:
                    if found_name and any(sc >= 200 for sc in discovered_emails.values()):
                        break
                    try:
                        sub_h, _ = fetch_html(su, timeout=4)
                        if sub_h:
                            combined_html += " " + sub_h
                            harvest_chunk(sub_h)
                    except Exception:
                        continue
        except Exception:
            pass

    # 2. Check if any discovered personal email on the site outscores the generic email
    best_email = orig_email
    best_score = discovered_emails.get(orig_email, 60)
    upgrade_type = "none"

    sorted_cands = sorted(discovered_emails.items(), key=lambda kv: kv[1], reverse=True)
    for cand_em, cand_sc in sorted_cands:
        if cand_em == orig_email or cand_sc <= best_score:
            continue
        cand_dom = cand_em.split("@", 1)[1]
        if not inspect_domain_dns_and_gateway(cand_dom, mx_cache=mx_cache)["has_mx"]:
            continue
        ver = verify_email_waterfall(
            cand_em,
            website_hint=website or f"https://{orig_dom}",
            pre_attested_live_website=True,
            use_bounceban=False,
            bb_cache=bb_cache,
            mx_cache=mx_cache,
        )
        if ver.get("safe_to_send"):
            best_email = cand_em
            best_score = cand_sc
            row["Email"] = cand_em
            row["Verification Status"] = f"{ver.get('result')} ({ver.get('score', 94)})"
            row["Mail Gateway"] = ver.get("gateway", gateway)
            upgrade_type = "personal_email_on_site" if cand_sc >= 200 else "leadership_role_email_on_site"
            if not found_name:
                inferred = infer_name_from_personal_email(cand_em)
                if inferred:
                    found_name = inferred
            break

    # 3. For Microsoft 365 (`m365`) domains with a Named Decision-Maker (and still on a generic email),
    #    test passive non-bouncing M365 `GetCredentialType` (`IfExistsResult == 0`) for their direct personal inbox!
    if best_score < 200 and found_name and gateway == "m365" and orig_dom:
        for m365_cand in generate_m365_personal_candidates(found_name, orig_dom):
            if m365_cand in discovered_emails:
                continue
            m365_res = check_m365_tenant_and_mailbox(m365_cand)
            if m365_res.get("is_m365_managed") and m365_res.get("exists") is True and m365_res.get("if_exists_result") == 0:
                # Guard against M365 tenants that return IfExistsResult==0 for every address (catch-all directory)
                canary = check_m365_tenant_and_mailbox(f"nonexistent.zz998877@{orig_dom}")
                if canary.get("if_exists_result") != 0:
                    best_email = m365_cand
                    best_score = 210
                    row["Email"] = m365_cand
                    row["Verification Status"] = "deliverable_m365_verified_personal (97)"
                    upgrade_type = "m365_verified_personal_email"
                    bb_cache[m365_cand] = {
                        "email": m365_cand,
                        "result": "deliverable_m365_verified_personal",
                        "score": 97,
                        "is_disposable": False,
                        "is_role": False,
                        "is_catch_all": False,
                        "safe_to_send": True,
                        "gateway": "m365",
                        "source": "layer2_m365_personal_upgrade",
                    }
                    break

    name_upgraded = False
    if found_name and not has_orig_human:
        row["Name"] = found_name
        row["Title"] = found_title or "Academy Director"
        name_upgraded = True
    if found_linkedin and not row.get("Person Linkedin Url"):
        row["Person Linkedin Url"] = found_linkedin

    meta = {
        "orig_email": orig_email,
        "new_email": row.get("Email"),
        "email_upgraded": row.get("Email") != orig_email,
        "upgrade_type": upgrade_type,
        "name_upgraded": name_upgraded,
        "found_name": row.get("Name"),
        "found_title": row.get("Title"),
    }
    return row, meta


def run_deep_generic_upgrade() -> dict:
    t0 = time.time()
    bb_cache = load_json_cache(BOUNCEBAN_CACHE_PATH)
    mx_cache = load_json_cache(MX_CACHE_PATH)

    tab1_path = ENRICHED_DIR / "01_brand_new_uncontacted_leads.csv"
    tab2_path = ENRICHED_DIR / "02_contacted_once_followup_queue.csv"

    with open(tab1_path, "r", encoding="utf-8-sig") as f:
        tab1_rows = list(csv.DictReader(f))
    with open(tab2_path, "r", encoding="utf-8-sig") as f:
        tab2_rows = list(csv.DictReader(f))

    # Identify all Safe To Send == TRUE rows with a generic email OR missing a human decision-maker name
    targets = []
    for tab_label, rows_list in (("Tab1", tab1_rows), ("Tab2", tab2_rows)):
        for idx, r in enumerate(rows_list):
            if r.get("Safe To Send") != "TRUE":
                continue
            em = (r.get("Email") or "").strip().lower()
            local = em.split("@", 1)[0] if "@" in em else ""
            nm = (r.get("Name") or "").strip()
            if local in GENERIC_PREFIXES or not is_valid_human_name(nm):
                targets.append((tab_label, idx, r))

    print(f"[Option 2 Deep Upgrade] Scanning {len(targets)} verified leads with generic emails or unnamed decision-makers across 32 concurrent workers...", flush=True)

    email_upgraded_cnt = 0
    name_upgraded_cnt = 0
    upgrade_types = {}
    sample_upgrades = []

    def _task(item: tuple[str, int, dict]) -> tuple[str, int, dict, dict]:
        t_label, r_idx, row_copy = item[0], item[1], dict(item[2])
        up_row, meta = upgrade_single_generic_lead(row_copy, bb_cache, mx_cache)
        return t_label, r_idx, up_row, meta

    with ThreadPoolExecutor(max_workers=32) as pool:
        futs = [pool.submit(_task, item) for item in targets]
        done = 0
        for fut in as_completed(futs):
            t_label, r_idx, up_row, meta = fut.result()
            if t_label == "Tab1":
                tab1_rows[r_idx] = up_row
            else:
                tab2_rows[r_idx] = up_row
            done += 1
            if meta["email_upgraded"]:
                email_upgraded_cnt += 1
                ut = meta["upgrade_type"]
                upgrade_types[ut] = upgrade_types.get(ut, 0) + 1
                if len(sample_upgrades) < 25:
                    sample_upgrades.append(meta)
            if meta["name_upgraded"]:
                name_upgraded_cnt += 1
                if not meta["email_upgraded"] and len(sample_upgrades) < 25:
                    sample_upgrades.append(meta)
            if done % 75 == 0 or done == len(targets):
                print(
                    f"  -> Processed {done}/{len(targets)} ({time.time()-t0:.1f}s) | "
                    f"Emails Upgraded: {email_upgraded_cnt} | New Named Decision-Makers Found: {name_upgraded_cnt}",
                    flush=True,
                )

    save_json_cache(bb_cache, BOUNCEBAN_CACHE_PATH)
    save_json_cache(mx_cache, MX_CACHE_PATH)

    for p, r_list in ((tab1_path, tab1_rows), (tab2_path, tab2_rows)):
        with open(p, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=MASTER_SHEET_COLUMNS)
            w.writeheader()
            w.writerows(r_list)

    # Re-run sequence payload generation so all upgraded names & personal emails flow into Seq 1, Seq 2, and Google Sheets!
    print("[Re-building Sequence Payloads & Syncing Master Google Sheet...]", flush=True)
    seq_summary = run_sequence_payload_generation()

    report = {
        "elapsed_seconds": round(time.time() - t0, 2),
        "total_scanned": len(targets),
        "emails_upgraded_from_generic": email_upgraded_cnt,
        "new_named_decision_makers_discovered": name_upgraded_cnt,
        "upgrade_types_breakdown": upgrade_types,
        "sample_upgrades": sample_upgrades,
        "sequence_summary": seq_summary,
    }
    with open(CACHE_DIR / "deep_generic_upgrade_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(json.dumps({k: v for k, v in report.items() if k != "sample_upgrades"}, indent=2))
    return report


if __name__ == "__main__":
    run_deep_generic_upgrade()
