"""Generate 6-Step Humanized Sequence Payloads, Pre-Send Audit Packet & Master Sheet Tabs.

Implements ADR-008, ADR-009, ADR-010, SPEC-04 & SPEC-06:
  1. Integrates `Services/humanizer` (blader/humanizer v4.0.0) and `Services/email-marketing-bible`
     (CosmoBlk/email-marketing-bible v2.8.4) via `pipelines/copy_engine/humanizer_and_emb_linter.py`.
  2. Sanitizes all untrusted contact slots (`Name`, `Company Name`, `Program Highlights`, `First_Touch_Date`)
     so internal CRM/scraper notes, city-as-first-name false positives (`Abu` from `Abu Dhabi`), and
     `"on recently"` grammar glitches never leak into emails.
  3. Generates 6-Step (3-Thread x 2-Touch, 21-day) humanized copy for every verified lead (`1,322` leads x `6`
     steps = `7,932` rendered emails) across `Football`, `Padel`, and `Cricket`:
       - Thread 1: Step 1 (`new_thread`, Day 1) -> Step 2 (`reply_to_thread`, Day 3/4)
       - Thread 2: Step 3 (`new_thread`, Day 7/8 — upfront $300/mo or $2,000/yr + Subsidy Program) -> Step 4 (`reply_to_thread`, Day 11/12 — 24h import + QSTP/Aspire/QCA proof)
       - Thread 3: Step 5 (`new_thread`, Day 16/17 — Athlete progress cards & retention) -> Step 6 (`reply_to_thread`, Day 21/22 — 3-sentence polite breakup & referral check)
  4. Runs `lint_email_step()` across all `7,932` rendered steps (`--lint-strict` aborts on any violation)
     and writes `data/verified_batches/presend_audit_packet.md` (`EMB §0` Pre-Send Packet).
  5. Exports updated CSVs and syncs the Read/Write Master Google Sheet (`1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw`)
     without touching any of the 4 read-only legacy sheets/docs (`ADR-007`).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from composio_sync.workspace_manager import call_composio_mcp
from config.settings import CACHE_DIR, ENRICHED_DIR, MASTER_SHEET_COLUMNS, VERIFIED_BATCHES_DIR
from copy_engine.humanizer_and_emb_linter import (
    count_body_words_excluding_footer,
    lint_email_step,
    sanitize_contact_slots,
    strip_ai_punctuation_and_unicode,
)
from enrichment.academy_enricher import build_custom_pain_opener, detect_sport_vertical

NEW_MASTER_SPREADSHEET_ID = "1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw"
DEMO_VIDEOS_DRIVE_URL = "https://drive.google.com/drive/folders/1YKjonTeJnu6b2FtJ6VqELzwCtr0ule5i?usp=drive_link"
VECTOR_ACADEMY_URL = "https://academy.sportsvector.co/"
SUBSIDY_PROGRAM_URL = "https://academy.sportsvector.co/subsidy-program"
SENDER_EMAIL = "sales@sportsvector.co"
SIGN_OFF_NAME = "Sales Vector Team"

NEW_THREAD_FOOTER = (
    f"Best,\n"
    f"{SIGN_OFF_NAME}\n"
    f"Vector Academy by Sports Vector ({VECTOR_ACADEMY_URL})\n"
    f"QSTP, Tech 1, Doha, Qatar · Reply \"stop\" to opt out."
)

REPLY_THREAD_FOOTER = (
    f"Best,\n"
    f"{SIGN_OFF_NAME}\n"
    f"Vector Academy ({VECTOR_ACADEMY_URL})"
)

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,15}")


def extract_source_tab(row: dict) -> str:
    rr = row.get("Rating & Reviews", "")
    ph = row.get("Program Highlights", "")
    if "Source: " in rr:
        return rr.split("Source: ", 1)[1].split("|")[0].strip()
    if ph.startswith("Source Tab: "):
        return ph.replace("Source Tab: ", "").strip()
    return ""


def clean_sport_for_row(row: dict) -> str:
    src = extract_source_tab(row)
    src_low = src.lower()
    comp = (row.get("Company Name") or "").strip()
    comp_low = comp.lower()

    if "padel" in src_low or re.search(r"\bpadel\b", comp_low):
        return "Padel"
    if "cricket" in src_low or "mlc" in src_low or re.search(r"\b(cricket|wicket|cricketer|t20)\b", comp_low):
        return "Cricket"
    if "football" in src_low or "gothia" in src_low:
        return "Football"

    detected = detect_sport_vertical(comp, src, row.get("Program Highlights", ""))
    if detected in ("Cricket", "Padel", "Football"):
        return detected
    return "Football"


def parse_historical_first_touch_map(txt_path: Path) -> dict[str, dict]:
    """Extract `{email_lower: {'date': ..., 'subject': ..., 'contact': ..., 'club': ...}}` from `widad_reachout.txt`."""
    if not txt_path.exists():
        return {}
    lines = [ln.strip() for ln in txt_path.read_text(encoding="utf-8", errors="replace").splitlines()]
    by_email: dict[str, dict] = {}
    cur_date = "July 2026"
    i = 0
    while i < len(lines):
        ln = lines[i]
        m_date = re.search(r"(\d{1,2}/\d{2}/\d{2,4})", ln)
        if m_date and ("---" in ln or ",,," in ln or len(ln) > 25):
            cur_date = m_date.group(1)

        if ln == "Club" or re.match(r"^\d+[\)\.]\s*Club$", ln):
            rec = {"date": cur_date, "club": "", "contact": "", "email": "", "subject": ""}
            j = i + 1
            cur_field = "club"
            while j < min(len(lines), i + 45):
                v = lines[j]
                if v == "Name of Contact":
                    cur_field = "contact"
                elif v == "Email":
                    cur_field = "email"
                elif v in ("Location", "From"):
                    cur_field = v.lower()
                elif v.startswith("Subject:"):
                    rec["subject"] = v.replace("Subject:", "").strip()
                    break
                elif re.match(r"^\d+[\)\.]\s*Club$", v) or v == "Club":
                    break
                elif v and not v.startswith("---"):
                    if cur_field in rec:
                        rec[cur_field] = (rec[cur_field] + " " + v).strip() if rec[cur_field] else v
                j += 1

            em_matches = EMAIL_RE.findall(rec["email"])
            if em_matches:
                clean_em = em_matches[0].lower()
                by_email[clean_em] = {
                    "date": rec["date"],
                    "club": rec["club"],
                    "contact": rec["contact"],
                    "subject": rec["subject"],
                }
        i += 1
    return by_email


def get_regional_ps(row: dict) -> str:
    """Layer 5: Concise regional bilingual / currency P.S. note on Step 1 (free of dashes)."""
    loc = f"{row.get('City & Country', '')} {extract_source_tab(row)}".lower()
    if any(k in loc for k in ("uae", "dubai", "abu dhabi", "sharjah", "qatar", "doha", "saudi", "riyadh", "jeddah", "kuwait", "bahrain", "oman", "middle east", "jordan", "egypt")):
        return "\n\nP.S. Vector Academy works in both English and Arabic (العربية) with local GCC currency invoicing."
    if any(k in loc for k in ("spain", "argentina", "madrid", "barcelona", "buenos aires", "mexico", "chile", "colombia")):
        return "\n\nP.D. Vector Academy incluye soporte en español y facturación en moneda local (responde \"sí\" para ver el video)."
    if any(k in loc for k in ("france", "paris", "lyon", "marseille", "belgium", "switzerland")):
        return "\n\nP.S. Vector Academy est disponible en français avec facturation locale (répondez \"oui\" pour recevoir la vidéo)."
    return ""


def _sport_proof_and_metrics(sport: str) -> tuple[str, str]:
    if sport == "Cricket":
        return (
            "where our cricket tools support the Qatar Cricket Association, Stallions Cricket Academy, PSL franchises, and PCB",
            "batting, bowling, and fielding milestones alongside our Crictier and Vector Vision tools",
        )
    if sport == "Padel":
        return (
            "where our sports tech supports Aspire Zone, ProSports, and Padel Connect partner clubs",
            "player level progression, clinic attendance streaks, and match readiness notes",
        )
    return (
        "where our sports tech supports Aspire Zone, ProSports, and Texas A&M at Qatar",
        "sprint times, passing accuracy, and coach feedback after each training block",
    )


def _truncate_subject_company(short_comp: str, max_len: int = 34) -> str:
    if len(short_comp) <= max_len:
        return short_comp
    words = short_comp.split()
    acc: list[str] = []
    for w in words:
        cand = " ".join(acc + [w])
        if len(cand) > max_len and acc:
            break
        acc.append(w)
    return " ".join(acc)


def build_seq1_brand_new_steps(row: dict) -> dict[str, str]:
    """Generate 6-Step Humanized Copy (3 Threads x 2 Touches) for Sequence 1 (Brand-New Uncontacted)."""
    sport = row.get("Sport Vertical", "Football")
    slots = sanitize_contact_slots(row, sport)
    greeting = slots["greeting"]
    comp = slots["short_comp"]
    subj_comp = _truncate_subject_company(comp)
    loc_tag = slots["loc_tag"]
    prog = slots["program_phrase"]
    reg_ps = get_regional_ps(row)
    proof_clause, metric_phrase = _sport_proof_and_metrics(sport)

    # Thread 1 — Step 1 (Day 1, new_thread): Sport-specific admin pain + 2-min video ask
    if sport == "Padel":
        s1_subj = f"{subj_comp} / clinic RSVPs and player billing"
        s1_core = (
            f"How is your team at {comp}{loc_tag} handling clinic RSVPs, court schedules, and package payments across {prog} right now?\n\n"
            f"Most padel clubs we speak with end up stuck between WhatsApp chats and separate booking sheets. That gets messy fast. "
            f"We built Vector Academy ({VECTOR_ACADEMY_URL}) at QSTP in Doha, alongside Padel Connect, so players confirm sessions in one tap, coaches check groups in court-side, and overdue balances show up right on the roster.\n\n"
            f"Worth sending over a 2-minute walkthrough video? Reply \"yes\" and I'll share the link.{reg_ps}"
        )
    elif sport == "Cricket":
        s1_subj = f"{subj_comp} / squad attendance and fee tracking"
        s1_core = (
            f"How are your coaches at {comp}{loc_tag} tracking session attendance and monthly fees across {prog} right now?\n\n"
            f"At Sports Vector, our Crictier and Vector Vision tools already support teams across the Qatar Cricket Association, PSL franchises, PCB, and Cricket South Africa. "
            f"We built Vector Academy ({VECTOR_ACADEMY_URL}) for the daily academy side. Parents confirm attendance in one tap, coaches check squads in from their phones, and unpaid fees show up right on the roster.\n\n"
            f"Worth sending a 2-minute walkthrough video? Reply \"yes\" and I'll share the link.{reg_ps}"
        )
    else:
        s1_subj = f"{subj_comp} / parent RSVPs and fee tracking"
        s1_core = (
            f"How are your coaches at {comp}{loc_tag} handling session attendance and monthly fee collection across {prog} right now?\n\n"
            f"Most football academies we speak with end up juggling a dozen parent WhatsApp groups and a fee spreadsheet someone updates on Sundays. That eats up evenings fast. "
            f"We built Vector Academy ({VECTOR_ACADEMY_URL}) at QSTP in Doha so parents confirm attendance in one tap, coaches check players in pitch-side, and overdue tuition shows up right on the roster.\n\n"
            f"Worth sending a 2-minute walkthrough video? Reply \"yes\" and I'll share the link.{reg_ps}"
        )
    s1_body = f"{greeting}\n\n{s1_core}\n\n{NEW_THREAD_FOOTER}"

    # Thread 1 — Step 2 (Day 3, reply_to_thread): Training-day coach & parent view
    s2_subj = s1_subj
    s2_body = (
        f"{greeting}\n\n"
        f"Quick note on how training days run for coaches using Vector Academy at an operation like {comp}.\n\n"
        f"Before a session starts, coaches already see exact headcounts on their phones from 1-tap parent RSVPs. "
        f"Parents get an automatic check-in alert when their player arrives, and any overdue monthly balance sits right next to the player's name.\n\n"
        f"Reply \"yes\" if you'd like me to send the 2-minute video link.\n\n"
        f"{REPLY_THREAD_FOOTER}"
    )

    # Thread 2 — Step 3 (Day 7, new_thread): Upfront $300/mo or $2,000/yr pricing + Subsidy Program
    s3_subj = f"Vector Academy pricing and subsidy for {subj_comp}"
    s3_body = (
        f"{greeting}\n\n"
        f"Full access to Vector Academy ({VECTOR_ACADEMY_URL}) is $300/month, or $2,000/year if billed annually (saving $1,600 a year).\n\n"
        f"That covers parent and player messaging, automated attendance check-ins, and monthly fee tracking across all squads at {comp}, with no per-coach charges. "
        f"Qualifying {sport.lower()} academies can also apply through our Vector Academy Subsidy Program ({SUBSIDY_PROGRAM_URL}), which includes a free tailored demo and full setup.\n\n"
        f"Want me to send over the 2-minute walkthrough video first? Just reply \"yes\".\n\n"
        f"{NEW_THREAD_FOOTER}"
    )

    # Thread 2 — Step 4 (Day 11, reply_to_thread): 24h white-glove import + QSTP/Aspire/QCA proof
    s4_subj = s3_subj
    s4_body = (
        f"{greeting}\n\n"
        f"A common worry for academy directors is whether switching software mid-season will slow their coaches down.\n\n"
        f"Our team imports {comp}'s existing spreadsheets, squad lists, and fee schedules in under 24 hours. "
        f"Backed by QSTP and the QRDI Council in Doha, {proof_clause}, we built the mobile app so coaches need zero training on day one.\n\n"
        f"Reply \"yes\" if you want the 2-minute walkthrough link.\n\n"
        f"{REPLY_THREAD_FOOTER}"
    )

    # Thread 3 — Step 5 (Day 16, new_thread): Athlete progress cards & term-over-term retention
    s5_subj = f"{subj_comp} / player progress cards and retention"
    s5_body = (
        f"{greeting}\n\n"
        f"Beyond cutting WhatsApp and fee-chasing admin, the main reason parents re-enroll each term is seeing clear progress.\n\n"
        f"Vector Academy ({VECTOR_ACADEMY_URL}) gives every player at {comp} a digital progress card tracking attendance streaks and {metric_phrase}. "
        f"Parents see real development on their phones instead of guessing how training is going.\n\n"
        f"Happy to send the 2-minute walkthrough video if you'd like a look. Just reply \"yes\".\n\n"
        f"{NEW_THREAD_FOOTER}"
    )

    # Thread 3 — Step 6 (Day 21, reply_to_thread): Polite 3-sentence breakup & right-director check
    s6_subj = s5_subj
    s6_body = (
        f"{greeting}\n\n"
        f"I know running {comp} keeps your week full, so I will stop following up here.\n\n"
        f"If simplifying parent communication, attendance, and fee collection comes up later this season, reply \"yes\" anytime and I'll send the video link. "
        f"Or if someone else at {comp} oversees operations, who would be best to speak with?\n\n"
        f"{REPLY_THREAD_FOOTER}"
    )

    raw_steps = {
        "Step_1_Subject": s1_subj,
        "Step_1_Body": s1_body,
        "Step_2_Subject": s2_subj,
        "Step_2_Body": s2_body,
        "Step_3_Subject": s3_subj,
        "Step_3_Body": s3_body,
        "Step_4_Subject": s4_subj,
        "Step_4_Body": s4_body,
        "Step_5_Subject": s5_subj,
        "Step_5_Body": s5_body,
        "Step_6_Subject": s6_subj,
        "Step_6_Body": s6_body,
    }
    return {k: strip_ai_punctuation_and_unicode(v) for k, v in raw_steps.items()}


def build_seq2_followup_steps(row: dict, hist_info: dict | None) -> dict[str, str]:
    """Generate 6-Step Humanized Copy (3 Threads x 2 Touches, ZERO fake 'Re:') for Sequence 2 (Contacted 1x)."""
    sport = row.get("Sport Vertical", "Football")
    raw_prev_date = (hist_info or {}).get("date") or "earlier this year"
    prev_subj_raw = (hist_info or {}).get("subject") or f"Quick question about {row.get('Company Name', 'your academy')}"
    slots = sanitize_contact_slots(row, sport, raw_prev_date)

    greeting = slots["greeting"]
    comp = slots["short_comp"]
    subj_comp = _truncate_subject_company(comp)
    prog = slots["program_phrase"]
    when_phrase = slots["when_phrase"]
    reg_ps = get_regional_ps(row)
    proof_clause, metric_phrase = _sport_proof_and_metrics(sport)

    # Thread 1 — Step 1 (Day 1, new_thread — NO fake 'Re:' prefix!)
    s1_subj = f"Following up on {subj_comp} / academy operations"
    if sport == "Padel":
        s1_core = (
            f"Our team sent a quick note {when_phrase} about {comp}, so I wanted to share what is new at Vector Academy ({VECTOR_ACADEMY_URL}) for {prog}.\n\n"
            f"Most padel clubs we talk to still juggle WhatsApp threads alongside separate court and package sheets. "
            f"Our latest release puts 1-tap player RSVPs, court-side coach check-ins, and Paid, Due, or Overdue balance tracking into one app. Setup takes one day.\n\n"
            f"Worth sending a 2-minute walkthrough video? Reply \"yes\" and I'll share the link.{reg_ps}"
        )
    elif sport == "Cricket":
        s1_core = (
            f"Our team sent a quick note {when_phrase} about {comp}, so I wanted to share what is new at Vector Academy ({VECTOR_ACADEMY_URL}) for {prog}.\n\n"
            f"Built by Sports Vector alongside our Crictier and Vector Vision tools, our latest release puts 1-tap parent RSVPs, mobile squad check-ins, and Paid, Due, or Overdue fee tracking into one app. Setup takes one day.\n\n"
            f"Worth sending a 2-minute walkthrough video? Reply \"yes\" and I'll share the link.{reg_ps}"
        )
    else:
        s1_core = (
            f"Our team sent a quick note {when_phrase} about {comp}, so I wanted to share what is new at Vector Academy ({VECTOR_ACADEMY_URL}) for {prog}.\n\n"
            f"Most football academies we talk to still juggle parent WhatsApp groups alongside separate fee spreadsheets. "
            f"Our latest release puts 1-tap parent RSVPs, pitch-side mobile check-ins, and Paid, Due, or Overdue tuition tracking into one app. Setup takes one day.\n\n"
            f"Worth sending a 2-minute walkthrough video? Reply \"yes\" and I'll share the link.{reg_ps}"
        )
    s1_body = f"{greeting}\n\n{s1_core}\n\n{NEW_THREAD_FOOTER}"

    # Thread 1 — Step 2 (Day 4, reply_to_thread): Training-day coach & parent view
    s2_subj = s1_subj
    s2_body = (
        f"{greeting}\n\n"
        f"Wanted to share what changes on training day when coaches at {comp} use Vector Academy.\n\n"
        f"Parents confirm attendance in one tap before practice, coaches check squads in on their phones in seconds, and any unpaid monthly fee is visible right on the roster without chasing bank screenshots.\n\n"
        f"Reply \"yes\" if you'd like the 2-minute walkthrough video link.\n\n"
        f"{REPLY_THREAD_FOOTER}"
    )

    # Thread 2 — Step 3 (Day 8, new_thread): Upfront $300/mo or $2,000/yr pricing + Subsidy Program
    s3_subj = f"Vector Academy pricing and subsidy for {subj_comp}"
    s3_body = (
        f"{greeting}\n\n"
        f"In case pricing or setup was on your mind for {comp}, full access to Vector Academy ({VECTOR_ACADEMY_URL}) is $300/month, or $2,000/year billed annually (saving $1,600 a year).\n\n"
        f"Every squad, coach, and parent workflow is included. Qualifying {sport.lower()} academies can also apply for our Vector Academy Subsidy Program ({SUBSIDY_PROGRAM_URL}), which includes a free tailored demo and full roster setup.\n\n"
        f"Want me to send over the 2-minute video link so you can take a quick look? Reply \"yes\".\n\n"
        f"{NEW_THREAD_FOOTER}"
    )

    # Thread 2 — Step 4 (Day 12, reply_to_thread): 24h roster migration + QSTP proof
    s4_subj = s3_subj
    s4_body = (
        f"{greeting}\n\n"
        f"If switching systems mid-season sounds painful, we handle that heavy lifting for {comp}.\n\n"
        f"Our onboarding team imports your current player spreadsheets, squad groups, and fee schedules in under 24 hours. "
        f"Backed by QSTP and the QRDI Council in Doha, {proof_clause}, coaches run everything from their phones on day one.\n\n"
        f"Reply \"yes\" and I'll send the 2-minute walkthrough video.\n\n"
        f"{REPLY_THREAD_FOOTER}"
    )

    # Thread 3 — Step 5 (Day 17, new_thread): Athlete progress cards & retention
    s5_subj = f"{subj_comp} / player progress cards and retention"
    s5_body = (
        f"{greeting}\n\n"
        f"One detail academy owners love in Vector Academy ({VECTOR_ACADEMY_URL}) is how much easier term renewals get when parents can see progress.\n\n"
        f"Each player at {comp} gets a clean digital report card combining attendance streaks with {metric_phrase}. Parents stay engaged all season instead of only hearing from the club when fees are due.\n\n"
        f"Reply \"yes\" if you'd like the 2-minute video link.\n\n"
        f"{NEW_THREAD_FOOTER}"
    )

    # Thread 3 — Step 6 (Day 22, reply_to_thread): Polite 3-sentence breakup & referral check
    s6_subj = s5_subj
    s6_body = (
        f"{greeting}\n\n"
        f"I know running {comp} keeps your schedule packed, so this will be my last note.\n\n"
        f"If upgrading parent communication, attendance, and fee tracking becomes a priority this season, reply \"yes\" anytime for the walkthrough video. "
        f"Or if another director at {comp} handles operations, who should I reach out to?\n\n"
        f"{REPLY_THREAD_FOOTER}"
    )

    raw_steps = {
        "First_Touch_Date": when_phrase,
        "First_Touch_Subject": strip_ai_punctuation_and_unicode(prev_subj_raw),
        "Step_1_Subject": s1_subj,
        "Step_1_Body": s1_body,
        "Step_2_Subject": s2_subj,
        "Step_2_Body": s2_body,
        "Step_3_Subject": s3_subj,
        "Step_3_Body": s3_body,
        "Step_4_Subject": s4_subj,
        "Step_4_Body": s4_body,
        "Step_5_Subject": s5_subj,
        "Step_5_Body": s5_body,
        "Step_6_Subject": s6_subj,
        "Step_6_Body": s6_body,
    }
    return {k: strip_ai_punctuation_and_unicode(v) for k, v in raw_steps.items()}


def ensure_sheet_tabs_exist(spreadsheet_id: str, tab_titles: list[str]) -> dict[str, int]:
    """Ensure the given tab titles exist in `spreadsheet_id` and return `{title: sheetId}`."""
    meta = call_composio_mcp(
        "COMPOSIO_MULTI_EXECUTE_TOOL",
        {
            "tools": [
                {
                    "tool_slug": "GOOGLESHEETS_GET_SPREADSHEET_INFO",
                    "arguments": {"spreadsheet_id": spreadsheet_id},
                }
            ],
            "sync_response_to_workbench": False,
        },
    )
    existing: dict[str, int] = {}
    try:
        results = meta.get("data", {}).get("results", [])
        sheets = results[0].get("response", {}).get("data", {}).get("sheets", [])
        for sh in sheets:
            props = sh.get("properties", {})
            existing[props.get("title", "")] = props.get("sheetId", 0)
    except Exception:
        pass

    missing = [t for t in tab_titles if t not in existing]
    if missing:
        tools_payload = [
            {
                "tool_slug": "GOOGLESHEETS_ADD_SHEET",
                "arguments": {
                    "spreadsheet_id": spreadsheet_id,
                    "title": t,
                    "force_unique": False,
                    "properties": {
                        "title": t,
                        "gridProperties": {"rowCount": 1500, "columnCount": 28, "frozenRowCount": 1},
                    },
                },
            }
            for t in missing
        ]
        create_resp = call_composio_mcp(
            "COMPOSIO_MULTI_EXECUTE_TOOL",
            {"tools": tools_payload, "sync_response_to_workbench": False},
        )
        try:
            for idx, r in enumerate(create_resp.get("data", {}).get("results", [])):
                add_sh = (
                    r.get("response", {})
                    .get("data", {})
                    .get("replies", [{}])[0]
                    .get("addSheet", {})
                )
                props = add_sh.get("properties", add_sh)
                t_name = props.get("title") or missing[idx]
                s_id = props.get("sheetId", add_sh.get("sheetId", 0))
                existing[t_name] = s_id
        except Exception:
            pass
    return existing


def write_presend_audit_packet(
    seq1_records: list[dict],
    seq2_records: list[dict],
    by_sport_counts: dict,
    lint_stats: dict,
) -> Path:
    """Write the EMB §0 / §4 Pre-Send Audit Packet with 5 full rendered 6-step samples."""
    packet_path = VERIFIED_BATCHES_DIR / "presend_audit_packet.md"
    samples = [
        ("Sample 1 — Seq 1 Football (Villarreal / Named Director)", next((r for r in seq1_records if "villarreal" in r["Company Name"].lower()), seq1_records[0])),
        ("Sample 2 — Seq 1 Padel (Dubai / GCC Arabic P.S. + Sanitized City Name)", next((r for r in seq1_records if "gaby reca" in r["Company Name"].lower() or r["Sport Vertical"] == "Padel"), seq1_records[0])),
        ("Sample 3 — Seq 1 Cricket (Board / Academy + QCA/PSL Proof)", next((r for r in seq1_records if r["Sport Vertical"] == "Cricket"), seq1_records[0])),
        ("Sample 4 — Seq 2 Follow-Up Football (Zero Fake 'Re:' + Clean Month Anchor)", next((r for r in seq2_records if r["Sport Vertical"] == "Football"), seq2_records[0])),
        ("Sample 5 — Seq 2 Follow-Up Padel", next((r for r in seq2_records if r["Sport Vertical"] == "Padel"), seq2_records[0])),
    ]

    lines = [
        "# Pre-Send Audit Packet (`EMB §0 / §4` & `SPEC-06`)",
        "",
        f"- **Exclusive Sender Mailbox:** `{SENDER_EMAIL}` (`6b0175ccab5430002047ffec`, Sign-off: `{SIGN_OFF_NAME}`)",
        f"- **Mailbox Pacing (`ADR-009`):** `90 / day` (`12 / hour`, `300s` spacing; `55/day` per sequence, `45/day` per step)",
        f"- **Compliance Footer:** `QSTP, Tech 1, Doha, Qatar · Reply \"stop\" to opt out.`",
        f"- **Sequence Structure (`ADR-010`):** `6 Steps` (`3 Threads x 2 Touches`: Steps 1, 3, 5 = `new_thread`; Steps 2, 4, 6 = `reply_to_thread`)",
        f"- **Total Verified Corporate Audience:** `{len(seq1_records) + len(seq2_records)}` (`{len(seq1_records)}` Seq 1 + `{len(seq2_records)}` Seq 2)",
        f"- **Sport Breakdown:** `{json.dumps(by_sport_counts)}`",
        f"- **Deterministic `humanizer` + `EMB` Lint Result:** `{lint_stats['passed_steps']} / {lint_stats['total_steps']}` steps passed (`{lint_stats['violations_count']}` violations)",
        f"- **Word Count Range (Excl. Footer):** `new_thread` = `{lint_stats['min_new_words']}–{lint_stats['max_new_words']}` words | `reply_to_thread` = `{lint_stats['min_reply_words']}–{lint_stats['max_reply_words']}` words",
        "",
        "---",
        "",
    ]

    for label, rec in samples:
        lines.append(f"## {label}")
        lines.append(f"- **Contact:** `{rec['First Name']} {rec['Last Name']}` (`{rec['Email']}`) | **Company:** `{rec['Company Name']}` | **Sport:** `{rec['Sport Vertical']}`")
        lines.append("")
        for s_idx in range(1, 7):
            t_mode = "new_thread" if s_idx in (1, 3, 5) else "reply_to_thread"
            subj = rec[f"Step_{s_idx}_Subject"]
            bdy = rec[f"Step_{s_idx}_Body"]
            wc = count_body_words_excluding_footer(bdy)
            lines.append(f"### Step {s_idx} (`{t_mode}` · `{wc}` body words)")
            lines.append(f"**Subject:** `{subj}`")
            lines.append("```text")
            lines.append(bdy)
            lines.append("```")
            lines.append("")

    packet_path.write_text("\n".join(lines), encoding="utf-8")
    return packet_path


def run_sequence_payload_generation(lint_strict: bool = True, skip_sheets: bool = False) -> dict:
    t0 = time.time()
    hist_map = parse_historical_first_touch_map(CACHE_DIR / "widad_reachout.txt")
    print(f"[1/6] Parsed {len(hist_map)} historical 1st-touch emails from widad_reachout.txt.", flush=True)

    tab1_path = ENRICHED_DIR / "01_brand_new_uncontacted_leads.csv"
    tab2_path = ENRICHED_DIR / "02_contacted_once_followup_queue.csv"

    with open(tab1_path, "r", encoding="utf-8-sig") as f:
        tab1_rows = list(csv.DictReader(f))
    with open(tab2_path, "r", encoding="utf-8-sig") as f:
        tab2_rows = list(csv.DictReader(f))

    fixed_count = 0
    for rows_list in (tab1_rows, tab2_rows):
        for r in rows_list:
            old_sp = r.get("Sport Vertical", "")
            new_sp = clean_sport_for_row(r)
            if old_sp != new_sp:
                fixed_count += 1
            r["Sport Vertical"] = new_sp
            slots = sanitize_contact_slots(r, new_sp)
            # Replace noisy scraper notes in Program Highlights with clean sanitized program phrase
            r["Program Highlights"] = slots["program_phrase"]
            r["Custom Pain Opener"] = strip_ai_punctuation_and_unicode(
                build_custom_pain_opener(
                    slots["short_comp"],
                    new_sp,
                    slots["program_phrase"],
                    [],
                )
            )

    print(f"[2/6] Sanitized slots & sport verticals across {len(tab1_rows) + len(tab2_rows)} leads ({fixed_count} sport tags adjusted).", flush=True)

    for path_item, rows_item in ((tab1_path, tab1_rows), (tab2_path, tab2_rows)):
        with open(path_item, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=MASTER_SHEET_COLUMNS)
            w.writeheader()
            w.writerows(rows_item)

    safe_tab1 = [r for r in tab1_rows if r.get("Safe To Send") == "TRUE"]
    safe_tab2 = [r for r in tab2_rows if r.get("Safe To Send") == "TRUE"]

    with open(VERIFIED_BATCHES_DIR / "global_all_verified_apollo_batch_2026-11-22.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MASTER_SHEET_COLUMNS)
        w.writeheader()
        w.writerows(safe_tab1)

    with open(VERIFIED_BATCHES_DIR / "tab2_followup_verified_apollo_batch_2026-11-22.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MASTER_SHEET_COLUMNS)
        w.writeheader()
        w.writerows(safe_tab2)

    step_cols = [
        "Step_1_Subject", "Step_1_Body",
        "Step_2_Subject", "Step_2_Body",
        "Step_3_Subject", "Step_3_Body",
        "Step_4_Subject", "Step_4_Body",
        "Step_5_Subject", "Step_5_Body",
        "Step_6_Subject", "Step_6_Body",
    ]
    seq1_fields = [
        "First Name", "Last Name", "Full Name", "Title", "Company Name", "Email",
        "Sender Mailbox", "Sequence Name", "Sport Vertical", "Program Highlights",
        "Custom Pain Opener", "Website", "Phone", "City & Country", "Mail Gateway",
        "Verification Status", "Source Tab",
        *step_cols,
    ]
    seq2_fields = [
        "First Name", "Last Name", "Full Name", "Title", "Company Name", "Email",
        "Sender Mailbox", "Sequence Name", "Sport Vertical", "Program Highlights",
        "Custom Pain Opener", "Website", "Phone", "City & Country", "Mail Gateway",
        "Verification Status", "Source Tab", "First_Touch_Date", "First_Touch_Subject",
        *step_cols,
    ]

    lint_violations: list[dict] = []
    total_steps_checked = 0
    new_wcs: list[int] = []
    reply_wcs: list[int] = []

    def _build_name_fields(r: dict) -> tuple[str, str, str]:
        sp = r.get("Sport Vertical", "Football")
        slots = sanitize_contact_slots(r, sp)
        verified_first = slots["first_name"]
        raw_name = strip_ai_punctuation_and_unicode(r.get("Name") or "").strip()
        if verified_first:
            parts = raw_name.split(None, 1)
            l_name = parts[1].strip() if len(parts) > 1 else ""
            full = f"{verified_first} {l_name}".strip()
            return verified_first, l_name, full
        return f"{slots['short_comp']} Team", "", f"{slots['short_comp']} Team"

    seq1_records = []
    for r in safe_tab1:
        f_name, l_name, full_name = _build_name_fields(r)
        steps = build_seq1_brand_new_steps(r)
        for s_idx in range(1, 7):
            is_new = s_idx in (1, 3, 5)
            subj = steps[f"Step_{s_idx}_Subject"]
            bdy = steps[f"Step_{s_idx}_Body"]
            errs = lint_email_step(
                subj,
                bdy,
                s_idx,
                is_new,
                proper_names=[r.get("Company Name", ""), r.get("City & Country", ""), f_name],
            )
            total_steps_checked += 1
            wc = count_body_words_excluding_footer(bdy)
            (new_wcs if is_new else reply_wcs).append(wc)
            if errs:
                lint_violations.append({"seq": 1, "email": r.get("Email"), "step": s_idx, "errors": errs})
        seq1_records.append({
            "First Name": f_name,
            "Last Name": l_name,
            "Full Name": full_name,
            "Title": r.get("Title", "Academy Director"),
            "Company Name": r.get("Company Name", ""),
            "Email": r.get("Email", ""),
            "Sender Mailbox": SENDER_EMAIL,
            "Sequence Name": "Seq 1: Vector Academy — Brand New Sports Academies (Cold 6-Step)",
            "Sport Vertical": r.get("Sport Vertical", "Football"),
            "Program Highlights": r.get("Program Highlights", ""),
            "Custom Pain Opener": r.get("Custom Pain Opener", ""),
            "Website": r.get("Website", ""),
            "Phone": r.get("Phone", ""),
            "City & Country": r.get("City & Country", ""),
            "Mail Gateway": r.get("Mail Gateway", ""),
            "Verification Status": r.get("Verification Status", ""),
            "Source Tab": extract_source_tab(r),
            **steps,
        })

    seq2_records = []
    for r in safe_tab2:
        f_name, l_name, full_name = _build_name_fields(r)
        em_low = (r.get("Email") or "").strip().lower()
        hist = hist_map.get(em_low)
        steps = build_seq2_followup_steps(r, hist)
        for s_idx in range(1, 7):
            is_new = s_idx in (1, 3, 5)
            subj = steps[f"Step_{s_idx}_Subject"]
            bdy = steps[f"Step_{s_idx}_Body"]
            errs = lint_email_step(
                subj,
                bdy,
                s_idx,
                is_new,
                proper_names=[r.get("Company Name", ""), r.get("City & Country", ""), f_name],
            )
            total_steps_checked += 1
            wc = count_body_words_excluding_footer(bdy)
            (new_wcs if is_new else reply_wcs).append(wc)
            if errs:
                lint_violations.append({"seq": 2, "email": r.get("Email"), "step": s_idx, "errors": errs})
        seq2_records.append({
            "First Name": f_name,
            "Last Name": l_name,
            "Full Name": full_name,
            "Title": r.get("Title", "Academy Director"),
            "Company Name": r.get("Company Name", ""),
            "Email": r.get("Email", ""),
            "Sender Mailbox": SENDER_EMAIL,
            "Sequence Name": "Seq 2: Vector Academy — Contacted 1x Follow-Up & Demo Video Offer (6-Step)",
            "Sport Vertical": r.get("Sport Vertical", "Football"),
            "Program Highlights": r.get("Program Highlights", ""),
            "Custom Pain Opener": r.get("Custom Pain Opener", ""),
            "Website": r.get("Website", ""),
            "Phone": r.get("Phone", ""),
            "City & Country": r.get("City & Country", ""),
            "Mail Gateway": r.get("Mail Gateway", ""),
            "Verification Status": r.get("Verification Status", ""),
            "Source Tab": extract_source_tab(r),
            **steps,
        })

    lint_stats = {
        "total_steps": total_steps_checked,
        "passed_steps": total_steps_checked - len(lint_violations),
        "violations_count": len(lint_violations),
        "sample_violations": lint_violations[:5],
        "min_new_words": min(new_wcs) if new_wcs else 0,
        "max_new_words": max(new_wcs) if new_wcs else 0,
        "min_reply_words": min(reply_wcs) if reply_wcs else 0,
        "max_reply_words": max(reply_wcs) if reply_wcs else 0,
    }
    print(f"[3/6] Linted {total_steps_checked} rendered emails via humanizer + EMB rules: {json.dumps(lint_stats)}", flush=True)
    if lint_strict and lint_violations:
        raise RuntimeError(f"Humanizer/EMB strict lint failed on {len(lint_violations)} steps: {lint_violations[:5]}")

    seq1_csv_path = VERIFIED_BATCHES_DIR / "seq1_brand_new_350_apollo_import.csv"
    with open(seq1_csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=seq1_fields)
        w.writeheader()
        w.writerows(seq1_records)

    seq2_csv_path = VERIFIED_BATCHES_DIR / "seq2_followup_433_apollo_import.csv"
    with open(seq2_csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=seq2_fields)
        w.writeheader()
        w.writerows(seq2_records)

    combined_all = []
    for rec in seq1_records:
        combined_all.append({
            "Sport Vertical": rec["Sport Vertical"],
            "Assigned Sequence": "Sequence 1 (Brand-New 6-Step)",
            "Sender Mailbox": SENDER_EMAIL,
            "Name": rec["Full Name"],
            "Title": rec["Title"],
            "Company Name": rec["Company Name"],
            "Email": rec["Email"],
            "Mail Gateway": rec["Mail Gateway"],
            "Verification Status": rec["Verification Status"],
            "City & Country": rec["City & Country"],
            "Source Tab": rec["Source Tab"],
            "Program Highlights": rec["Program Highlights"],
            "Custom Pain Opener": rec["Custom Pain Opener"],
            "Step 1 Subject": rec["Step_1_Subject"],
            "Step 3 Pricing Subject": rec["Step_3_Subject"],
            "Step 5 Retention Subject": rec["Step_5_Subject"],
            "Website": rec["Website"],
            "Phone": rec["Phone"],
        })
    for rec in seq2_records:
        combined_all.append({
            "Sport Vertical": rec["Sport Vertical"],
            "Assigned Sequence": "Sequence 2 (Follow-Up 6-Step)",
            "Sender Mailbox": SENDER_EMAIL,
            "Name": rec["Full Name"],
            "Title": rec["Title"],
            "Company Name": rec["Company Name"],
            "Email": rec["Email"],
            "Mail Gateway": rec["Mail Gateway"],
            "Verification Status": rec["Verification Status"],
            "City & Country": rec["City & Country"],
            "Source Tab": rec["Source Tab"],
            "Program Highlights": rec["Program Highlights"],
            "Custom Pain Opener": rec["Custom Pain Opener"],
            "Step 1 Subject": rec["Step_1_Subject"],
            "Step 3 Pricing Subject": rec["Step_3_Subject"],
            "Step 5 Retention Subject": rec["Step_5_Subject"],
            "Website": rec["Website"],
            "Phone": rec["Phone"],
        })

    sport_order = {"Football": 0, "Padel": 1, "Cricket": 2}
    combined_all.sort(key=lambda x: (sport_order.get(x["Sport Vertical"], 3), x["Assigned Sequence"], x["Company Name"]))

    by_sport_counts = {}
    for sp in ("Football", "Padel", "Cricket"):
        sub = [x for x in combined_all if x["Sport Vertical"] == sp]
        s1_cnt = sum(1 for x in sub if "Sequence 1" in x["Assigned Sequence"])
        s2_cnt = sum(1 for x in sub if "Sequence 2" in x["Assigned Sequence"])
        by_sport_counts[sp] = {"total": len(sub), "seq1_brand_new": s1_cnt, "seq2_followup": s2_cnt}
        sp_csv = VERIFIED_BATCHES_DIR / f"verified_{sp.lower()}_{len(sub)}.csv"
        with open(sp_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(combined_all[0].keys()))
            w.writeheader()
            w.writerows(sub)

    packet_path = write_presend_audit_packet(seq1_records, seq2_records, by_sport_counts, lint_stats)
    print(f"[4/6] Wrote EMB Pre-Send Audit Packet -> {packet_path}", flush=True)

    # Build humanized `Sequence Copybook & Reply Playbook` tab
    copybook_rows = [
        ["Section / Sequence", "Step / Asset", "Day / Thread Mode", "Sender Mailbox", "Pricing / Offer Hook", "Subject Line", "Humanized Email Body / Playbook Script"],
        [
            "GLOBAL CONFIGURATION (ADR-008 / ADR-009 / ADR-010)",
            "Sender, Pacing, Pricing & Demo Videos Asset",
            "Always Active",
            SENDER_EMAIL,
            "$300/month or $2,000/year (+ Free Demo & Subsidy Program)",
            "Vector Academy — 6-Step Humanized Outbound Architecture",
            f"Sender Mailbox: {SENDER_EMAIL} (90/day mailbox cap, 12/hr, 300s spacing; 55/day per sequence, 45/day per step)\n"
            f"Sign-Off & Compliance Footer: {SIGN_OFF_NAME} · QSTP, Tech 1, Doha, Qatar · Reply \"stop\" to opt out.\n"
            f"Pricing: $300/month or $2,000/year (saves $1,600/year)\n"
            f"Interested-Reply Demo Videos Google Drive Folder: {DEMO_VIDEOS_DRIVE_URL}\n"
            f"Subsidy Program URL: {SUBSIDY_PROGRAM_URL}\n"
            f"Platform URL: {VECTOR_ACADEMY_URL}",
        ],
        [
            "INTERESTED-REPLY PLAYBOOK (Send Immediately When a Prospect Replies 'Yes' / 'Send Video')",
            "Immediate In-Thread Reply + Demo Video Drive Folder",
            "Within 2 Hours of Positive Reply (reply_to_thread)",
            SENDER_EMAIL,
            "$300/month or $2,000/year + Optional 15-Min Walkthrough",
            "Re: (same thread)",
            f"Hi {{{{First Name}}}},\n\n"
            f"Thanks for getting back to me. Here is the Google Drive folder with our short Vector Academy walkthrough videos:\n\n"
            f"{DEMO_VIDEOS_DRIVE_URL}\n\n"
            f"You'll see how coaches check squads in from their phones, how parents confirm attendance in one tap instead of messaging across WhatsApp groups, and how Paid, Due, and Overdue fees update automatically on the roster.\n\n"
            f"Full access is $300/month or $2,000/year (and qualifying academies can apply for our Subsidy Program at {SUBSIDY_PROGRAM_URL}). Our team also imports your current spreadsheets and squad lists in under 24 hours.\n\n"
            f"Once you've had a quick look, let me know if you want to see how it looks set up for {{{{Company Name}}}}.\n\n"
            f"Best,\n"
            f"{SIGN_OFF_NAME}\n"
            f"Vector Academy by Sports Vector ({VECTOR_ACADEMY_URL})",
        ],
    ]

    sample_fb_s1 = next((x for x in seq1_records if x["Sport Vertical"] == "Football"), seq1_records[0])
    sample_pd_s1 = next((x for x in seq1_records if x["Sport Vertical"] == "Padel"), seq1_records[0])
    sample_cr_s1 = next((x for x in seq1_records if x["Sport Vertical"] == "Cricket"), seq1_records[0])
    sample_s2 = seq2_records[0]

    seq1_schedule_labels = (
        (1, "Day 1 · new_thread (Thread 1)"),
        (2, "Day 3 · reply_to_thread (Thread 1)"),
        (3, "Day 7 · new_thread (Thread 2: Pricing & Subsidy)"),
        (4, "Day 11 · reply_to_thread (Thread 2: 24h Import & QSTP Proof)"),
        (5, "Day 16 · new_thread (Thread 3: Progress Cards & Retention)"),
        (6, "Day 21 · reply_to_thread (Thread 3: Polite Close & Referral)"),
    )
    for step_idx, day_label in seq1_schedule_labels:
        copybook_rows.append([
            f"SEQUENCE 1: Brand-New Cold 6-Step ({len(seq1_records)} Verified Leads)",
            f"Step {step_idx} (Football Sample: {sample_fb_s1['Company Name']})",
            day_label,
            SENDER_EMAIL,
            "$300/mo or $2,000/yr + Subsidy" if step_idx == 3 else "2-Min Walkthrough Video ('Reply yes')",
            sample_fb_s1[f"Step_{step_idx}_Subject"],
            sample_fb_s1[f"Step_{step_idx}_Body"],
        ])

    copybook_rows.append([
        "SEQUENCE 1: Padel Variant",
        f"Step 1 (Padel Sample: {sample_pd_s1['Company Name']})",
        "Day 1 · new_thread",
        SENDER_EMAIL,
        "2-Min Walkthrough Video ('Reply yes')",
        sample_pd_s1["Step_1_Subject"],
        sample_pd_s1["Step_1_Body"],
    ])
    copybook_rows.append([
        "SEQUENCE 1: Cricket Variant",
        f"Step 1 (Cricket Sample: {sample_cr_s1['Company Name']})",
        "Day 1 · new_thread",
        SENDER_EMAIL,
        "2-Min Walkthrough Video ('Reply yes')",
        sample_cr_s1["Step_1_Subject"],
        sample_cr_s1["Step_1_Body"],
    ])

    seq2_schedule_labels = (
        (1, "Day 1 · new_thread (Thread 1: Honest Follow-Up)"),
        (2, "Day 4 · reply_to_thread (Thread 1)"),
        (3, "Day 8 · new_thread (Thread 2: Pricing & Subsidy)"),
        (4, "Day 12 · reply_to_thread (Thread 2: 24h Import & QSTP Proof)"),
        (5, "Day 17 · new_thread (Thread 3: Progress Cards & Retention)"),
        (6, "Day 22 · reply_to_thread (Thread 3: Polite Close & Referral)"),
    )
    for step_idx, day_label in seq2_schedule_labels:
        copybook_rows.append([
            f"SEQUENCE 2: Contacted-1x Follow-Up 6-Step ({len(seq2_records)} Verified Leads)",
            f"Step {step_idx} (Follow-Up Sample: {sample_s2['Company Name']})",
            day_label,
            SENDER_EMAIL,
            "$300/mo or $2,000/yr + Subsidy" if step_idx == 3 else "2-Min Walkthrough Video ('Reply yes')",
            sample_s2[f"Step_{step_idx}_Subject"],
            sample_s2[f"Step_{step_idx}_Body"],
        ])

    tab_gids: dict[str, int] = {}
    if not skip_sheets:
        new_tab_names = ["Verified By Sport (783 Ready)", "Sequence Copybook & Reply Playbook"]
        tab_gids = ensure_sheet_tabs_exist(NEW_MASTER_SPREADSHEET_ID, new_tab_names)
        print(f"[5/6] Syncing 6-step humanized tabs to Master Google Sheet {NEW_MASTER_SPREADSHEET_ID}...", flush=True)

        mat_tab1 = [MASTER_SHEET_COLUMNS] + [[str(r.get(c, "")) for c in MASTER_SHEET_COLUMNS] for r in tab1_rows]
        mat_tab2 = [MASTER_SHEET_COLUMNS] + [[str(r.get(c, "")) for c in MASTER_SHEET_COLUMNS] for r in tab2_rows]
        sport_cols = list(combined_all[0].keys())
        mat_sport = [sport_cols] + [[str(r.get(c, "")) for c in sport_cols] for r in combined_all]

        call_composio_mcp(
            "COMPOSIO_MULTI_EXECUTE_TOOL",
            {
                "tools": [
                    {
                        "tool_slug": "GOOGLESHEETS_VALUES_UPDATE",
                        "arguments": {
                            "spreadsheet_id": NEW_MASTER_SPREADSHEET_ID,
                            "range": "'Brand New Uncontacted Leads'!A1",
                            "value_input_option": "USER_ENTERED",
                            "values": mat_tab1,
                        },
                    },
                    {
                        "tool_slug": "GOOGLESHEETS_VALUES_UPDATE",
                        "arguments": {
                            "spreadsheet_id": NEW_MASTER_SPREADSHEET_ID,
                            "range": "'Contacted 1x (Follow-Up Queue)'!A1",
                            "value_input_option": "USER_ENTERED",
                            "values": mat_tab2,
                        },
                    },
                    {
                        "tool_slug": "GOOGLESHEETS_VALUES_UPDATE",
                        "arguments": {
                            "spreadsheet_id": NEW_MASTER_SPREADSHEET_ID,
                            "range": "'Verified By Sport (783 Ready)'!A1",
                            "value_input_option": "USER_ENTERED",
                            "values": mat_sport,
                        },
                    },
                    {
                        "tool_slug": "GOOGLESHEETS_VALUES_UPDATE",
                        "arguments": {
                            "spreadsheet_id": NEW_MASTER_SPREADSHEET_ID,
                            "range": "'Sequence Copybook & Reply Playbook'!A1",
                            "value_input_option": "USER_ENTERED",
                            "values": copybook_rows,
                        },
                    },
                ],
                "sync_response_to_workbench": False,
            },
        )
    else:
        print("[5/6] --skip-sheets enabled; skipped Master Google Sheet upload.", flush=True)

    summary = {
        "elapsed_seconds": round(time.time() - t0, 2),
        "sender_mailbox": SENDER_EMAIL,
        "sign_off": SIGN_OFF_NAME,
        "pricing": "$300/month or $2,000/year",
        "num_steps_per_sequence": 6,
        "demo_videos_drive_url": DEMO_VIDEOS_DRIVE_URL,
        "total_verified_ready": len(combined_all),
        "seq1_brand_new_count": len(seq1_records),
        "seq2_followup_count": len(seq2_records),
        "by_sport": by_sport_counts,
        "lint_stats": lint_stats,
        "presend_audit_packet": str(packet_path),
        "sheet_tab_gids": tab_gids,
        "files_exported": [
            str(seq1_csv_path),
            str(seq2_csv_path),
        ],
    }
    with open(CACHE_DIR / "sequence_payload_generation_report.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(f"[6/6] Done: {json.dumps(summary, indent=2)}")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate 6-step humanized sequence payloads & Pre-Send Audit Packet")
    parser.add_argument("--lint-strict", action="store_true", default=True, help="Abort if any rendered step fails humanizer/EMB lint")
    parser.add_argument("--skip-sheets", action="store_true", help="Generate CSVs and Pre-Send Packet without pushing to Google Sheets")
    args = parser.parse_args()
    run_sequence_payload_generation(lint_strict=args.lint_strict, skip_sheets=args.skip_sheets)
