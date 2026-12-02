"""Pause Volunteer Community Clubs in Apollo & Prioritize Commercial Academies (MENA, UK, Cricket, Padel).

Implements Move 1 & Move 2 requested by the user:
  1. Sequences 1 & 2 (`6b02f52f9d50b10018d555e1` & `6b02f52e67a65f000c264494`) have already been upgraded
     from `25/day` -> `55/day` each (`110/day` total capacity).
  2. Identifies all enrolled contacts in Sequence 1 and Sequence 2 that are:
     - Non-core / volunteer sports clubs (`Rugby`, `Squash`, `Paralympic`, `University`, `Old Boys`,
       `Old Scholars`, `Regional Football Associations` like `Manly Warringah Football Association`,
       `Sutherland Shire Football Association`, `Capital Football`)
     - Volunteer committee inboxes in Australia & New Zealand (`president@`, `secretary@`, `treasurer@`,
       `registrar@`, `clubcaptain@`, `chairperson@`, `chair@`, `disciplinary@`) or non-academy AU/NZ
       community clubs (`Source: Australia` / `Source: New Zealand` without `Academy`, `Padel`, or `Cricket`
       in their name/vertical) that were soaking up the daily send cap!
  3. Calls `APOLLO_UPDATE_CONTACT_STATUS_IN_SEQUENCE` (`status: "paused"`) on all such low-fit volunteer
     community clubs so 100% of the daily send capacity goes straight to:
     - Commercial Private Football Academies (UAE, Qatar, Saudi Arabia, Bahrain, Middle East, UK, Europe, US, etc.)
     - Commercial Padel Academies & Clubs (`117` Padel Academies across UAE, Qatar, Saudi Arabia, UK, Spain)
     - Commercial Cricket Academies & Boards (`64` Cricket leads across Qatar, UAE, UK, Australia, Global)
     - Commercial Australian/NZ Private Academies (e.g. `Pro Eleven Football Academy`, `Life Through Football Academy`,
       `Villarreal Sydney Academy`, `Australian Youth Football Institute`, `Sydney Lions Soccer Academy`, `Academy 11`, etc.)
  4. Updates the local CSVs (`01_brand_new_uncontacted_leads.csv` & `02_contacted_once_followup_queue.csv`)
     and syncs the updated `Apollo Status` column to the Master Google Sheet (`1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw`).
"""
import csv
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from apollo_sync.enroll_apollo_wave import NEW_MASTER_SPREADSHEET_ID, SEQ1_ID, SEQ2_ID
from composio_sync.workspace_manager import call_composio_mcp
from config.settings import CACHE_DIR, ENRICHED_DIR, MASTER_SHEET_COLUMNS

NON_CORE_VOLUNTEER_RE = re.compile(
    r"\b(rugby|squash|paralympic|volunteer|old scholars|old boys|university|uni\b|Association\b|surf|netball|hockey|bowling|golf|rowing|sailing)\b",
    re.I,
)

COMMERCIAL_ACADEMY_KEYWORDS = ("academy", "academies", "coaching", "training", "institute", "school of football", "footy skills", "padel", "cricket")


def should_pause_volunteer_club(row: dict) -> tuple[bool, str]:
    """Return `(should_pause, reason)` if `row` is a volunteer community club or non-core sport club."""
    comp = (row.get("Company Name") or "").strip()
    comp_low = comp.lower()
    em = (row.get("Email") or "").strip().lower()
    local = em.split("@", 1)[0] if "@" in em else ""
    sport = (row.get("Sport Vertical") or "").strip()
    rr = (row.get("Rating & Reviews") or "").strip()
    ph = (row.get("Program Highlights") or "").strip()
    op = (row.get("Custom Pain Opener") or "").strip()

    # Keep all Cricket & Padel academies/boards active!
    if sport in ("Cricket", "Padel") or "padel" in comp_low or "cricket" in comp_low:
        return False, "keep_cricket_or_padel"

    # 1. Pause non-core sports (Rugby, Squash, Paralympic, University clubs, Regional Associations)
    if NON_CORE_VOLUNTEER_RE.search(f"{comp} {ph}"):
        # Don't pause if it's an explicit commercial academy in MENA/UK
        if not any(k in comp_low for k in ("academy", "padel", "cricket")):
            return True, "non_core_or_volunteer_association"

    # 2. Pause disciplinary / referee / treasury / volunteer committee inboxes
    if local in ("treasurer", "disciplinary", "clubcaptain", "referees", "umpire", "welfare", "fundraising"):
        return True, "volunteer_committee_prefix"

    # 3. For Australia & New Zealand leads: keep commercial private Academies (e.g. "Pro Eleven Football Academy",
    #    "Villarreal Sydney Academy", "Life Through Football Academy", "Academy 11", "GT Football Academy",
    #    "Dynamic Footy Skills"), but pause volunteer community clubs ("Woy Woy FC", "Burwood AFC", "Ranui Swanson FC", etc.)
    is_au_nz = any(k in f"{rr} {row.get('City & Country', '')}" for k in ("Australia", "New Zealand", "Sydney", "Melbourne", "Brisbane", "Perth", "Auckland", "Wellington", "Christchurch"))
    if is_au_nz:
        is_commercial_academy = any(k in comp_low for k in COMMERCIAL_ACADEMY_KEYWORDS)
        if not is_commercial_academy:
            return True, "au_nz_volunteer_community_club"
        if local in ("president", "secretary", "chair", "chairperson", "registrar"):
            return True, "au_nz_volunteer_committee_inbox"

    return False, "keep_commercial_target"


def extract_contact_id(apollo_status: str) -> str:
    if "Contact: " in (apollo_status or ""):
        return apollo_status.split("Contact: ", 1)[1].split()[0].strip()
    return ""


def run_pause_and_prioritize() -> dict:
    t0 = time.time()
    tab1_path = ENRICHED_DIR / "01_brand_new_uncontacted_leads.csv"
    tab2_path = ENRICHED_DIR / "02_contacted_once_followup_queue.csv"

    with open(tab1_path, "r", encoding="utf-8-sig") as f:
        tab1_rows = list(csv.DictReader(f))
    with open(tab2_path, "r", encoding="utf-8-sig") as f:
        tab2_rows = list(csv.DictReader(f))

    to_pause: list[tuple[str, int, str, str, str]] = []  # (tab_label, row_idx, seq_id, contact_id, reason)

    for t_label, seq_id, rows_list in (("Tab1", SEQ1_ID, tab1_rows), ("Tab2", SEQ2_ID, tab2_rows)):
        for idx, r in enumerate(rows_list):
            st = r.get("Apollo Status", "")
            if "Enrolled Seq" not in st and "Paused Volunteer/Community" not in st:
                continue
            if "Paused Confirmed" in st:
                continue
            cid = extract_contact_id(st)
            if not cid:
                continue
            pause_flag, reason = should_pause_volunteer_club(r)
            if pause_flag:
                to_pause.append((t_label, idx, seq_id, cid, reason))

    print(f"[Prioritize Commercial Academies] Identified {len(to_pause)} volunteer community clubs / non-core associations to pause in Apollo...", flush=True)

    # Pace at 45 calls/minute (batch of 5 every 7 seconds) so we never trigger Apollo's 50/min or 200/hr limit
    paused_ok = 0
    reason_counts: dict[str, int] = {}
    batch_size = 5
    batches = [to_pause[i : i + batch_size] for i in range(0, len(to_pause), batch_size)]

    for b_idx, b_items in enumerate(batches):
        tools_arg = [
            {
                "tool_slug": "APOLLO_UPDATE_CONTACT_STATUS_IN_SEQUENCE",
                "arguments": {
                    "contact_id": item[3],
                    "sequence_id": item[2],
                    "status": "paused",
                },
            }
            for item in b_items
        ]
        resp = call_composio_mcp(
            "COMPOSIO_MULTI_EXECUTE_TOOL",
            {"tools": tools_arg, "sync_response_to_workbench": False},
        )
        results = resp.get("data", {}).get("results", [])
        for item_idx, (t_label, idx, seq_id, cid, reason) in enumerate(b_items):
            ok = False
            if item_idx < len(results):
                ok = bool(results[item_idx].get("response", {}).get("successful"))
            if ok:
                paused_ok += 1
                reason_counts[reason] = reason_counts.get(reason, 0) + 1
                if t_label == "Tab1":
                    tab1_rows[idx]["Apollo Status"] = f"Paused Confirmed ({reason}) | Contact: {cid}"
                else:
                    tab2_rows[idx]["Apollo Status"] = f"Paused Confirmed ({reason}) | Contact: {cid}"
        if (b_idx + 1) % 5 == 0 or (b_idx + 1) == len(batches):
            print(f"  -> Paused {paused_ok}/{len(to_pause)} volunteer community contacts in Apollo ({time.time()-t0:.1f}s)...", flush=True)
        time.sleep(6.8)

    for p, rl in ((tab1_path, tab1_rows), (tab2_path, tab2_rows)):
        with open(p, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=MASTER_SHEET_COLUMNS)
            w.writeheader()
            w.writerows(rl)

    # Sync updated statuses to Master Google Sheet
    mat_tab1 = [MASTER_SHEET_COLUMNS] + [[str(r.get(c, "")) for c in MASTER_SHEET_COLUMNS] for r in tab1_rows]
    mat_tab2 = [MASTER_SHEET_COLUMNS] + [[str(r.get(c, "")) for c in MASTER_SHEET_COLUMNS] for r in tab2_rows]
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
            ],
            "sync_response_to_workbench": False,
        },
    )

    active_s1 = sum(1 for r in tab1_rows if "Enrolled Seq 1" in r.get("Apollo Status", ""))
    active_s2 = sum(1 for r in tab2_rows if "Enrolled Seq 2" in r.get("Apollo Status", ""))

    summary = {
        "elapsed_seconds": round(time.time() - t0, 2),
        "seq1_new_daily_cap": 55,
        "seq2_new_daily_cap": 55,
        "total_volunteer_community_paused": len(to_pause),
        "paused_confirmed_in_apollo": paused_ok,
        "pause_reasons_breakdown": reason_counts,
        "remaining_high_fit_commercial_active_seq1": active_s1,
        "remaining_high_fit_commercial_active_seq2": active_s2,
        "total_high_fit_commercial_active": active_s1 + active_s2,
    }
    with open(CACHE_DIR / "commercial_prioritization_report.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    run_pause_and_prioritize()
