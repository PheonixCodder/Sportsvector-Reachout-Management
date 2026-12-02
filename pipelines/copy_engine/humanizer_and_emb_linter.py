"""Deterministic Slot Sanitizer + 26-Pattern Humanizer & Email-Marketing-Bible Linter.

Implements SPEC-06 (`specs/06-copywriting-humanizer-and-send-gates.md`) and ADR-010,
translating the rules from:
  1. `Services/humanizer/SKILL.md` (blader/humanizer v4.0.0 — 26 AI writing tells)
  2. `Services/email-marketing-bible/` (CosmoBlk/email-marketing-bible v2.8.4 — cold-email.md,
     copy.md, deliverability.md, compliance.md, thresholds.md)
into a deterministic Python gate that runs on every contact slot and every rendered email step.
"""
from __future__ import annotations

import argparse
import calendar
import re
import sys

# Invisible / smuggling Unicode characters (EMB deliverability.md §5)
INVISIBLE_UNICODE_RE = re.compile(
    r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff\U000e0000-\U000e007f]"
)

URL_RE = re.compile(r"https?://\S+")

# Blacklisted AI words (EMB SKILL.md §5 + blader/humanizer SKILL.md §12, §16, §18)
BLACKLISTED_AI_WORDS = {
    "delve",
    "delves",
    "delving",
    "leverage",
    "leveraging",
    "foster",
    "fostering",
    "ignite",
    "empower",
    "empowering",
    "unleash",
    "streamline",
    "streamlining",
    "navigate",
    "navigating",
    "seamless",
    "seamlessly",
    "robust",
    "cutting-edge",
    "transformative",
    "multifaceted",
    "pivotal",
    "dynamic",
    "comprehensive",
    "tapestry",
    "landscape",
    "beacon",
    "realm",
    "journey",
    "furthermore",
    "moreover",
    "crucial",
    "meticulous",
    "meticulously",
    "testament",
    "underscore",
    "underscoring",
    "groundbreaking",
    "boasts",
    "spearhead",
}

BLACKLISTED_AI_PHRASES = (
    "in today's fast-paced",
    "i hope this email finds you well",
    "i hope this finds you well",
    "let that sink in",
    "read that again",
    "here's the thing",
    "the real question is",
    "at its core",
    "serves as",
    "stands as",
    "functions as",
    "not just a",
    "it's not just",
    "more than just",
    "5 to 10 hours",
    "10-15 separate",
    "10–15 separate",
    "on recently",
    "leadership team",
)

# Internal CRM / scraper tokens that must NEVER appear inside rendered copy
SCRAPER_NOISE_MARKERS = (
    ";",
    "prospect",
    "review count",
    "reviews suggests",
    "suggests significant",
    "find email",
    "email via",
    "source tab",
    "source:",
    "http://",
    "https://",
    "named",
    "website",
    "todo",
    "tbd",
    "n/a",
    "small review",
    "licensed ",
    "operating nationally",
    "spanish coaching",
)

# Tokens that frequently appear in `Name` on scraped listings but are NOT human first names
NON_HUMAN_FIRST_NAMES = {
    "",
    "abu",
    "al",
    "el",
    "bin",
    "ibn",
    "st",
    "saint",
    "new",
    "old",
    "south",
    "north",
    "east",
    "west",
    "central",
    "greater",
    "royal",
    "united",
    "city",
    "fc",
    "sc",
    "afc",
    "cc",
    "dubai",
    "doha",
    "qatar",
    "riyadh",
    "jeddah",
    "bahrain",
    "oman",
    "kuwait",
    "jordan",
    "sydney",
    "melbourne",
    "brisbane",
    "perth",
    "auckland",
    "london",
    "manchester",
    "birmingham",
    "liverpool",
    "spain",
    "madrid",
    "barcelona",
    "uk",
    "uae",
    "usa",
    "us",
    "info",
    "admin",
    "administration",
    "administrator",
    "sales",
    "contact",
    "office",
    "club",
    "academy",
    "academies",
    "team",
    "coach",
    "coaching",
    "coaches",
    "head",
    "director",
    "manager",
    "management",
    "founder",
    "owner",
    "secretary",
    "president",
    "treasurer",
    "chairman",
    "chair",
    "registrar",
    "hello",
    "support",
    "enquiries",
    "inquiries",
    "reception",
    "bookings",
    "media",
    "communications",
    "operations",
    "sport",
    "sports",
    "padel",
    "cricket",
    "football",
    "soccer",
    "tennis",
    "squash",
    "youth",
    "junior",
    "pro",
    "elite",
    "private",
    "global",
    "international",
    "national",
    "australian",
    "british",
    "mrs",
    "mr",
    "ms",
    "dr",
    "prof",
}

COLON_BULLET_RE = re.compile(r"(?m)^\s*[•\-\*]\s+[A-Z][^:\n]{2,45}:\s+")


def strip_ai_punctuation_and_unicode(text: str) -> str:
    """Remove invisible Unicode tags, normalize curly quotes, and strip em/en dashes outside URLs."""
    if not text:
        return ""
    cleaned = INVISIBLE_UNICODE_RE.sub("", text)
    cleaned = (
        cleaned.replace("“", '"')
        .replace("”", '"')
        .replace("‘", "'")
        .replace("’", "'")
    )

    # Protect URLs while replacing em/en dashes and spaced double-hyphens
    urls: list[str] = []

    def _stash_url(match: re.Match) -> str:
        urls.append(match.group(0))
        return f"__URL_TOKEN_{len(urls) - 1}__"

    masked = URL_RE.sub(_stash_url, cleaned)
    masked = re.sub(r"\s*[—–]\s*", ", ", masked)
    masked = re.sub(r"\s+--\s+", ", ", masked)
    masked = re.sub(r",\s*,", ",", masked)
    masked = re.sub(r"[ \t]{2,}", " ", masked)
    masked = re.sub(r"\n{3,}", "\n\n", masked)

    for idx, u in enumerate(urls):
        masked = masked.replace(f"__URL_TOKEN_{idx}__", u)
    return masked.strip()


def shorten_company_name(raw_company: str) -> str:
    """Clean noisy suffixes like '/ Board' or '@ Venue' so company names read naturally in prose."""
    comp = strip_ai_punctuation_and_unicode(raw_company or "your academy").strip()
    comp = re.sub(r"\s*/\s*Board\b", "", comp, flags=re.I)
    comp = re.sub(r"\s*@\s*.*$", "", comp)
    comp = re.sub(r"\s+\([^)]*\)\s*$", "", comp)
    return comp.strip(" -|,") or "your academy"


def extract_verified_first_name(raw_name: str, company_name: str, city_country: str) -> str:
    """Return a clean human first name, or `""` if `raw_name` looks like a city, club, or role."""
    nm = strip_ai_punctuation_and_unicode(raw_name or "").strip()
    if not nm or any(ch.isdigit() for ch in nm) or "@" in nm:
        return ""

    low_full = nm.lower()
    if any(bad in low_full for bad in ("abu dhabi", "saudi arabia", "south africa", "south korea", "new zealand", "new south", "st ives", "st louis", "el salvador", "al ain", "al ahli", "al nassr", "al hilal", "al sadd", "team leadership", "leadership team", "club secretary")):
        return ""

    # Tokenize and strip honorifics
    parts = [p.strip(",.()\"'") for p in nm.split() if p.strip(",.()\"'")]
    while parts and parts[0].lower() in {"mr", "mrs", "ms", "miss", "dr", "prof", "coach"}:
        parts.pop(0)
    if not parts:
        return ""

    first = parts[0]
    first_low = first.lower()
    if len(first) < 2 or len(first) > 18:
        return ""
    if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿ'\-]+$", first):
        return ""
    if first_low in NON_HUMAN_FIRST_NAMES:
        return ""

    # Reject if `first` is literally the first word of the company name or city
    comp_words = {
        re.sub(r"[^a-z]", "", w.lower())
        for w in (company_name or "").split()
        if len(w) >= 3
    }
    loc_words = {
        re.sub(r"[^a-z]", "", w.lower())
        for w in (city_country or "").replace(",", " ").split()
        if len(w) >= 3
    }
    first_alpha = re.sub(r"[^a-z]", "", first_low)
    if first_alpha in loc_words:
        return ""
    # Only reject matching company word if the full name has >=2 words matching company name
    if first_alpha in comp_words and len(parts) >= 2:
        second_alpha = re.sub(r"[^a-z]", "", parts[1].lower())
        if second_alpha in comp_words or second_alpha in NON_HUMAN_FIRST_NAMES:
            return ""

    # Title-case cleanly if all lowercase or ALL CAPS
    if first.islower() or first.isupper():
        first = first.capitalize()
    return first


def sanitize_program_phrase(raw_program: str, sport: str) -> str:
    """Return a clean, factual program phrase or sport-native default; strip all scraper/CRM notes."""
    ph = strip_ai_punctuation_and_unicode(raw_program or "").strip()
    ph_low = ph.lower()

    is_noisy = (
        not ph
        or len(ph) > 72
        or any(marker in ph_low for marker in SCRAPER_NOISE_MARKERS)
        or any(ch.isdigit() for ch in ph if "u-" not in ph_low and "u8" not in ph_low and "u1" not in ph_low and "1-on-1" not in ph_low)
    )
    if not is_noisy:
        # Lowercase leading word unless it starts with U-12 / UEFA / FIFA
        if not re.match(r"^(U-\d+|UEFA|FIFA|ICC|LTA|FIP)\b", ph):
            ph = ph[0].lower() + ph[1:]
        return ph.rstrip(".")

    if sport == "Padel":
        return "coaching clinics and court sessions"
    if sport == "Cricket":
        return "coaching squads and net sessions"
    return "youth squads and weekly training sessions"


def sanitize_historical_date(raw_date: str) -> str:
    """Convert raw dates (`20/07/2026`, `recently`, `July 2026`) into natural phrasing (`in July`, `earlier this year`)."""
    d = (raw_date or "").strip()
    if not d or d.lower() in {"recently", "unknown", "n/a"}:
        return "earlier this year"

    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{2,4})$", d)
    if m:
        day_num, month_num = int(m.group(1)), int(m.group(2))
        if 1 <= month_num <= 12:
            return f"in {calendar.month_name[month_num]}"
        if 1 <= day_num <= 12:
            return f"in {calendar.month_name[day_num]}"

    for month_idx in range(1, 13):
        m_name = calendar.month_name[month_idx]
        if m_name.lower() in d.lower():
            return f"in {m_name}"
    return "earlier this year"


def sanitize_contact_slots(row: dict, sport: str, raw_prev_date: str = "") -> dict[str, str]:
    """Produce 100% sanitized, human-safe template slots for a contact row."""
    raw_comp = (row.get("Company Name") or "your academy").strip()
    short_comp = shorten_company_name(raw_comp)
    city_country = strip_ai_punctuation_and_unicode(row.get("City & Country") or "")
    city = city_country.split(",")[0].strip() if city_country else ""
    if city.lower() in {"unknown", "n/a", "global"}:
        city = ""

    first_name = extract_verified_first_name(
        row.get("Name") or "",
        raw_comp,
        city_country,
    )
    greeting = f"Hi {first_name}," if first_name else f"Hi {short_comp} team,"
    program_phrase = sanitize_program_phrase(row.get("Program Highlights") or "", sport)
    when_phrase = sanitize_historical_date(raw_prev_date)

    loc_tag = ""
    if city and city.lower() not in short_comp.lower() and len(city) <= 24:
        loc_tag = f" in {city}"

    return {
        "first_name": first_name,
        "greeting": greeting,
        "short_comp": short_comp,
        "city": city,
        "loc_tag": loc_tag,
        "program_phrase": program_phrase,
        "when_phrase": when_phrase,
    }


def count_body_words_excluding_footer(body: str) -> int:
    """Count prose words in the email body above the `Best,` / `Sales Vector Team` sign-off."""
    main_part = body.split("\nBest,\n", 1)[0].split("\nBest regards,\n", 1)[0]
    # Also exclude optional P.S. / P.D. regional line from core pitch word cap check
    main_part = re.split(r"\n\nP\.[SD]\.\s", main_part, maxsplit=1)[0]
    tokens = re.findall(r"[A-Za-z0-9À-ÖØ-öø-ÿ'$%./\-]+", main_part)
    return len(tokens)


def lint_email_step(
    subject: str,
    body: str,
    step_num: int,
    is_new_thread: bool,
    proper_names: list[str] | None = None,
) -> list[str]:
    """Validate `subject` and `body` against SPEC-06 (`Services/humanizer` + `Services/email-marketing-bible`)."""
    errors: list[str] = []
    subj = subject or ""
    bdy = body or ""
    combined = f"{subj}\n{bdy}"
    combined_low = combined.lower()

    # 1. Invisible Unicode check
    if INVISIBLE_UNICODE_RE.search(combined):
        errors.append("contains_invisible_unicode")

    # 2. Threading honesty check (EMB copy.md §4 & deliverability.md §3)
    if is_new_thread:
        if not subj.strip():
            errors.append("new_thread_missing_subject")
        if re.match(r"^\s*(re|fwd|fw)\s*:", subj, flags=re.I):
            errors.append(f"fake_reply_prefix_on_new_thread_step_{step_num}")
        if len(subj.strip()) > 78:
            errors.append(f"subject_too_long_{len(subj.strip())}_chars")

    # 3. Em / en dash & spaced double-hyphen ban outside URLs (humanizer §8 + EMB copy.md §3)
    masked = URL_RE.sub("", combined)
    if "—" in masked or "–" in masked or " -- " in masked:
        errors.append("contains_em_or_en_dash")

    # 4. Colon-labeled bullet brochure ban (humanizer §6 & §19)
    if len(COLON_BULLET_RE.findall(bdy)) >= 2:
        errors.append("contains_colon_labeled_bullet_list")

    # 5. Blacklisted AI vocabulary (EMB §5 + humanizer §12, §16, §18; exempt proper names per humanizer 'When not to act')
    masked_for_vocab = masked
    for pname in (proper_names or []):
        if pname and pname.strip():
            masked_for_vocab = re.sub(re.escape(pname.strip()), " ", masked_for_vocab, flags=re.I)
            masked_for_vocab = re.sub(re.escape(shorten_company_name(pname)), " ", masked_for_vocab, flags=re.I)
    words_in_text = {w.lower() for w in re.findall(r"\b[a-zA-Z][a-zA-Z\-]+\b", masked_for_vocab)}
    hit_words = sorted(words_in_text.intersection(BLACKLISTED_AI_WORDS))
    if hit_words:
        errors.append(f"blacklisted_ai_words:{','.join(hit_words)}")

    for phrase in BLACKLISTED_AI_PHRASES:
        if phrase in combined_low:
            errors.append(f"blacklisted_ai_phrase:{phrase}")

    # 6. Leaked scraper / template placeholder check
    if "{{" in combined or "}}" in combined or "[first" in combined_low or "[company" in combined_low:
        errors.append("unrendered_template_placeholder")
    for noise in ("review count", "reviews suggests", "find email via", "source tab:", "strong prospect"):
        if noise in combined_low:
            errors.append(f"leaked_scraper_note:{noise}")

    # 7. Word count bounds (EMB cold-email.md: 50-125w on cold starters; shorter on thread bumps)
    wc = count_body_words_excluding_footer(bdy)
    if is_new_thread:
        if wc < 42 or wc > 122:
            errors.append(f"new_thread_word_count_out_of_bounds:{wc}")
    else:
        if wc < 26 or wc > 98:
            errors.append(f"reply_thread_word_count_out_of_bounds:{wc}")

    # 8. Sign-off & compliance footer check (ADR-010 & EMB §4)
    if "Sales Vector Team" not in bdy:
        errors.append("missing_sales_vector_team_signoff")
    if is_new_thread:
        if "https://academy.sportsvector.co/" not in bdy:
            errors.append("missing_canonical_url_on_new_thread")
        if "QSTP, Tech 1, Doha, Qatar" not in bdy:
            errors.append("missing_physical_address_on_new_thread")
        if "opt out" not in combined_low:
            errors.append("missing_opt_out_on_new_thread")

    return errors


def _run_self_test() -> int:
    """Verify slot sanitization and linter catch every previously observed bug."""
    sys.stdout.reconfigure(encoding="utf-8")

    # Test 1: Leaked CRM note in Villarreal / Life Through Football
    bad_row = {
        "Name": "Abu Dhabi",
        "Company Name": "Gaby Reca Padel Academy Downtown Dubai",
        "City & Country": "Dubai, UAE",
        "Program Highlights": "Coach George named; 126 reviews suggests significant scale; strong prospect",
    }
    slots = sanitize_contact_slots(bad_row, "Padel", "recently")
    assert slots["first_name"] == "", f"Expected empty first_name for 'Abu Dhabi', got {slots['first_name']}"
    assert slots["greeting"] == "Hi Gaby Reca Padel Academy Downtown Dubai team,"
    assert "prospect" not in slots["program_phrase"]
    assert slots["when_phrase"] == "earlier this year"

    # Test 2: Valid human decision-maker + valid date
    good_row = {
        "Name": "Jacobo Muñoz Sirera",
        "Company Name": "Villarreal Sydney Academy",
        "City & Country": "Sydney, Australia",
        "Program Highlights": "Licensed Villarreal brand; Spanish coaching staff; email via villarrealacademysydney site",
    }
    slots2 = sanitize_contact_slots(good_row, "Football", "20/07/2026")
    assert slots2["first_name"] == "Jacobo"
    assert slots2["greeting"] == "Hi Jacobo,"
    assert slots2["program_phrase"] == "youth squads and weekly training sessions"
    assert slots2["when_phrase"] == "in July"

    # Test 3: Linter catches fake Re:, em dashes, colon bullets, and blacklisted words
    bad_errs = lint_email_step(
        "Re: Quick question about seamlessly streamlining your academy",
        "Hi Abu,\n\nIt's not just a tool — it's a pivotal shift:\n• Feature One: Does X\n• Feature Two: Does Y\n\nSave 5 to 10 hours.\n\nBest,\nSales Vector Team",
        step_num=1,
        is_new_thread=True,
    )
    assert "fake_reply_prefix_on_new_thread_step_1" in bad_errs
    assert "contains_em_or_en_dash" in bad_errs
    assert "contains_colon_labeled_bullet_list" in bad_errs
    assert any(e.startswith("blacklisted_ai_words:") for e in bad_errs)

    # Test 4: Clean compliant email passes with 0 errors
    clean_body = (
        "Hi Jacobo,\n\n"
        "How are your coaches at Villarreal Sydney Academy handling session attendance and monthly fee tracking across youth squads and weekly training sessions right now?\n\n"
        "Most football academies we speak with end up juggling a dozen parent WhatsApp groups and a fee spreadsheet someone updates on Sundays. "
        "We built Vector Academy (https://academy.sportsvector.co/) at QSTP in Doha so parents confirm attendance in one tap, coaches check players in from their phones on the pitch, and overdue tuition shows up right on the squad roster.\n\n"
        "Worth sending over a short 2-minute walkthrough video? Just reply \"yes\" and I'll share the link.\n\n"
        "Best,\n"
        "Sales Vector Team\n"
        "Vector Academy by Sports Vector (https://academy.sportsvector.co/)\n"
        "QSTP, Tech 1, Doha, Qatar · Reply \"stop\" to opt out."
    )
    clean_errs = lint_email_step(
        "Villarreal Sydney Academy / squad RSVPs and fee tracking",
        clean_body,
        step_num=1,
        is_new_thread=True,
    )
    assert clean_errs == [], f"Expected 0 errors on clean email, got: {clean_errs}"
    print("[humanizer_and_emb_linter] ALL SELF-TESTS PASSED (0 errors on compliant copy; all historical bugs caught).")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Slot Sanitizer + 26-Pattern Humanizer & EMB Linter")
    parser.add_argument("--self-test", action="store_true", help="Run built-in unit tests")
    args = parser.parse_args()
    if args.self_test:
        raise SystemExit(_run_self_test())
