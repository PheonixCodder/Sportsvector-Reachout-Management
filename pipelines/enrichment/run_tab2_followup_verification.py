"""Batch 6-Layer Verification & Enrichment Runner for Tab 2: `Contacted 1x (Follow-Up Queue)`.

Evaluates all 850 corporate-domain leads in `data/enriched/02_contacted_once_followup_queue.csv`
(leads that received 1 manual email in `Widad Crictier ReachOut` between June 29 and August 11, 2026
and have not replied yet).

Strict Guarantees:
  1. Never touches the 4 read-only legacy sheets/docs (`ADR-007`).
  2. Preserves the exact 1st-touch date and sender mailbox (`sales@`, `partnership@`, `widad@`)
     in `Rating & Reviews` while enriching the academy's `Sport Vertical`, `Program Highlights`,
     `Custom Pain Opener`, and running the 6-Layer Email Verification Waterfall.
  3. Sorts `Safe To Send == TRUE` corporate leads to the top of Tab 2 (`gid=45372599`) in the
     NEW Master Google Sheet (`1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw`) and exports
     the 100% verified Follow-Up Apollo batch to `data/verified_batches/`.
"""
import csv
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from composio_sync.workspace_manager import call_composio_mcp
from config.settings import CACHE_DIR, ENRICHED_DIR, MASTER_SHEET_COLUMNS, VERIFIED_BATCHES_DIR
from enrichment.academy_enricher import enrich_academy_record
from verification.multi_layer_verifier import (
    BOUNCEBAN_CACHE_PATH,
    MX_CACHE_PATH,
    load_json_cache,
    save_json_cache,
)

NEW_MASTER_SPREADSHEET_ID = "1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw"


def _extract_source_tab(row: dict) -> str:
    ph = row.get("Program Highlights", "")
    if ph.startswith("Source Tab: "):
        return ph.replace("Source Tab: ", "").strip()
    return "Follow-Up"


def run_tab2_followup_verification() -> dict:
    tab2_csv = ENRICHED_DIR / "02_contacted_once_followup_queue.csv"
    with open(tab2_csv, "r", encoding="utf-8-sig") as f:
        all_tab2 = list(csv.DictReader(f))

    target_indices = [
        idx
        for idx, r in enumerate(all_tab2)
        if r.get("Safe To Send") == "PENDING_6_LAYER_VERIFY"
        or (r.get("Mail Gateway") == "corporate_domain" and "Sent 1x" in r.get("Verification Status", ""))
    ]

    print(f"[Tab 2 Follow-Up Wave] Found {len(target_indices)} corporate-domain leads in Tab 2 to verify & enrich.", flush=True)

    bb_cache = load_json_cache(BOUNCEBAN_CACHE_PATH)
    mx_cache = load_json_cache(MX_CACHE_PATH)
    t0 = time.time()

    def _worker(row_idx: int) -> tuple[int, dict]:
        orig = all_tab2[row_idx]
        source_tab = _extract_source_tab(orig)
        first_touch_meta = orig.get("Rating & Reviews", "")
        enr = enrich_academy_record(
            orig,
            free_mode_verify=True,
            bb_cache=bb_cache,
            mx_cache=mx_cache,
            max_subpages=1,
        )
        enr["City & Country"] = orig.get("City & Country", enr.get("City & Country", ""))
        enr["Rating & Reviews"] = f"Source: {source_tab} | {first_touch_meta}".strip(" |")
        if enr.get("Safe To Send") == "TRUE":
            enr["Apollo Status"] = f"Verified Follow-Up Ready ({first_touch_meta})"
        else:
            enr["Apollo Status"] = f"Hold Follow-Up ({enr.get('Verification Status')})"
        return row_idx, enr

    if target_indices:
        with ThreadPoolExecutor(max_workers=28) as pool:
            futs = [pool.submit(_worker, idx) for idx in target_indices]
            done_cnt = 0
            for fut in as_completed(futs):
                r_idx, enr_row = fut.result()
                all_tab2[r_idx] = enr_row
                done_cnt += 1
                if done_cnt % 50 == 0 or done_cnt == len(target_indices):
                    print(f"  -> Processed {done_cnt}/{len(target_indices)} Tab 2 Follow-Up academies ({time.time()-t0:.1f}s)...", flush=True)
                if done_cnt % 150 == 0:
                    save_json_cache(bb_cache, BOUNCEBAN_CACHE_PATH)
                    save_json_cache(mx_cache, MX_CACHE_PATH)
                    with open(tab2_csv, "w", newline="", encoding="utf-8") as f:
                        w = csv.DictWriter(f, fieldnames=MASTER_SHEET_COLUMNS)
                        w.writeheader()
                        w.writerows(all_tab2)

        save_json_cache(bb_cache, BOUNCEBAN_CACHE_PATH)
        save_json_cache(mx_cache, MX_CACHE_PATH)

    def _sort_key(r: dict) -> tuple:
        is_safe = 0 if r.get("Safe To Send") == "TRUE" else 1
        is_corp = 0 if r.get("Mail Gateway") not in ("free_webmail", "no_mx", "invalid", "blocked_domain", "role_trap", "none") else 1
        has_person = 0 if r.get("Name") and r.get("Name") != "Academy Director" else 1
        return (is_safe, is_corp, has_person, r.get("Rating & Reviews", ""))

    all_tab2.sort(key=_sort_key)

    with open(tab2_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MASTER_SHEET_COLUMNS)
        w.writeheader()
        w.writerows(all_tab2)

    all_safe_followup = [r for r in all_tab2 if r.get("Safe To Send") == "TRUE"]
    date_tag = time.strftime("%Y-%m-%d")
    followup_verified_csv = VERIFIED_BATCHES_DIR / f"tab2_followup_verified_apollo_batch_{date_tag}.csv"
    with open(followup_verified_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MASTER_SHEET_COLUMNS)
        w.writeheader()
        w.writerows(all_safe_followup)

    by_tab = {}
    gateways = {}
    statuses = {}
    named_safe_count = 0

    for r in all_tab2:
        gw = r.get("Mail Gateway", "unknown")
        if gw == "free_webmail":
            continue
        rr = r.get("Rating & Reviews", "")
        src = rr.split("Source: ")[1].split("|")[0].strip() if "Source: " in rr else "Follow-Up"
        if src not in by_tab:
            by_tab[src] = {"total_corp": 0, "verified_safe": 0, "named_safe": 0, "m365_blocked": 0, "dead_mx": 0, "unattested_hold": 0}
        by_tab[src]["total_corp"] += 1

        gateways[gw] = gateways.get(gw, 0) + 1
        st = r.get("Verification Status", "unknown").split(" (")[0]
        statuses[st] = statuses.get(st, 0) + 1

        if r.get("Safe To Send") == "TRUE":
            by_tab[src]["verified_safe"] += 1
            if r.get("Name") and r.get("Name") != "Academy Director":
                by_tab[src]["named_safe"] += 1
                named_safe_count += 1
        elif st == "undeliverable_m365_user_not_found":
            by_tab[src]["m365_blocked"] += 1
        elif st in ("no_email_found", "undeliverable"):
            by_tab[src]["dead_mx"] += 1
        else:
            by_tab[src]["unattested_hold"] += 1

    print(f"[Sheets Sync] Updating 'Contacted 1x (Follow-Up Queue)' ({len(all_tab2)} rows, {len(all_safe_followup)} verified TRUE) in {NEW_MASTER_SPREADSHEET_ID}...", flush=True)
    mat_tab2 = [MASTER_SHEET_COLUMNS] + [[str(r.get(c, "")) for c in MASTER_SHEET_COLUMNS] for r in all_tab2]
    call_composio_mcp(
        "COMPOSIO_MULTI_EXECUTE_TOOL",
        {
            "tools": [
                {
                    "tool_slug": "GOOGLESHEETS_VALUES_UPDATE",
                    "arguments": {
                        "spreadsheet_id": NEW_MASTER_SPREADSHEET_ID,
                        "range": "'Contacted 1x (Follow-Up Queue)'!A1",
                        "value_input_option": "USER_ENTERED",
                        "values": mat_tab2,
                    },
                }
            ],
            "sync_response_to_workbench": False,
        },
    )

    report = {
        "total_tab2_corporate_evaluated": sum(v["total_corp"] for v in by_tab.values()),
        "total_verified_safe_to_send": len(all_safe_followup),
        "total_named_decision_makers_safe": named_safe_count,
        "gateways_fingerprinted": gateways,
        "verification_results_breakdown": statuses,
        "by_source_tab": by_tab,
        "followup_verified_csv": str(followup_verified_csv),
    }
    with open(CACHE_DIR / "tab2_followup_verification_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"[COMPLETE] Total Tab 2 Follow-Up Corporate Verified Safe-To-Send: {len(all_safe_followup)} (including {named_safe_count} Named Decision-Makers)!")
    print(json.dumps(report["verification_results_breakdown"], indent=2))
    return report


if __name__ == "__main__":
    run_tab2_followup_verification()
