"""Global Batch Enrichment & 6-Layer Verification Runner for All Remaining Brand-New Corporate Leads.

Processes all remaining `PENDING_6_LAYER_VERIFY` corporate leads in
`data/enriched/01_brand_new_uncontacted_leads.csv` (`US Football club`, `Australia`,
`ICC Cricket Council`, `South Africa`, `Gothia Cup`, `Turkey`, `UK Kids Football Academy`,
`Nigeria`, `Spain`, `New Zealand`, `Uk Padel`, `Argentina`), plus the matched emails in
`04_high_fit_needs_email_enrichment.csv`.

Strict Guarantees:
  1. Never touches the 4 read-only legacy sheets/docs (`ADR-007`).
  2. Uses high-concurrency thread pool (`max_workers=28`) with thread-safe in-memory + disk
     caching (`bounceban_cache.json` and `mx_gateway_cache.json`).
  3. Checkpoints progress to disk every 100 leads and updates the NEW Master Google Sheet
     (`1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw`) and `data/verified_batches/` upon completion.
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
    rr = row.get("Rating & Reviews", "")
    if ph.startswith("Source Tab: "):
        return ph.replace("Source Tab: ", "").strip()
    if "Source: " in rr:
        return rr.split("Source: ")[1].split("|")[0].strip()
    return "Global"


def run_global_wave() -> dict:
    brand_new_csv = ENRICHED_DIR / "01_brand_new_uncontacted_leads.csv"
    with open(brand_new_csv, "r", encoding="utf-8-sig") as f:
        all_brand_new = list(csv.DictReader(f))

    target_indices = [
        idx
        for idx, r in enumerate(all_brand_new)
        if r.get("Safe To Send") == "PENDING_6_LAYER_VERIFY"
        or (r.get("Mail Gateway") == "corporate_domain" and r.get("Verification Status", "").startswith("Brand New"))
    ]

    print(f"[Global Wave] Found {len(target_indices)} remaining unverified Brand-New Corporate leads to enrich & verify.", flush=True)

    bb_cache = load_json_cache(BOUNCEBAN_CACHE_PATH)
    mx_cache = load_json_cache(MX_CACHE_PATH)
    t0 = time.time()

    def _worker(row_idx: int) -> tuple[int, dict]:
        orig = all_brand_new[row_idx]
        source_tab = _extract_source_tab(orig)
        enr = enrich_academy_record(
            orig,
            free_mode_verify=True,
            bb_cache=bb_cache,
            mx_cache=mx_cache,
            max_subpages=1,
        )
        enr["City & Country"] = orig.get("City & Country", enr.get("City & Country", ""))
        enr["Rating & Reviews"] = f"Source: {source_tab}"
        return row_idx, enr

    if target_indices:
        with ThreadPoolExecutor(max_workers=28) as pool:
            futs = [pool.submit(_worker, idx) for idx in target_indices]
            done_cnt = 0
            for fut in as_completed(futs):
                r_idx, enr_row = fut.result()
                all_brand_new[r_idx] = enr_row
                done_cnt += 1
                if done_cnt % 50 == 0 or done_cnt == len(target_indices):
                    print(f"  -> Processed {done_cnt}/{len(target_indices)} global corporate academies ({time.time()-t0:.1f}s)...", flush=True)
                if done_cnt % 100 == 0:
                    save_json_cache(bb_cache, BOUNCEBAN_CACHE_PATH)
                    save_json_cache(mx_cache, MX_CACHE_PATH)
                    with open(brand_new_csv, "w", newline="", encoding="utf-8") as f:
                        w = csv.DictWriter(f, fieldnames=MASTER_SHEET_COLUMNS)
                        w.writeheader()
                        w.writerows(all_brand_new)

        save_json_cache(bb_cache, BOUNCEBAN_CACHE_PATH)
        save_json_cache(mx_cache, MX_CACHE_PATH)

    # Sort all_brand_new so Safe To Send == TRUE leads with Named Decision-Makers come first
    def _sort_key(r: dict) -> tuple:
        is_safe = 0 if r.get("Safe To Send") == "TRUE" else 1
        is_corp = 0 if r.get("Mail Gateway") not in ("free_webmail", "no_mx", "invalid", "blocked_domain", "role_trap", "none") else 1
        has_person = 0 if r.get("Name") and r.get("Name") != "Academy Director" else 1
        return (is_safe, is_corp, has_person, r.get("Rating & Reviews", ""))

    all_brand_new.sort(key=_sort_key)

    with open(brand_new_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MASTER_SHEET_COLUMNS)
        w.writeheader()
        w.writerows(all_brand_new)

    # Export all 100% verified safe_to_send Brand-New Corporate leads to data/verified_batches/
    all_safe = [r for r in all_brand_new if r.get("Safe To Send") == "TRUE"]
    date_tag = time.strftime("%Y-%m-%d")
    master_verified_csv = VERIFIED_BATCHES_DIR / f"global_all_verified_apollo_batch_{date_tag}.csv"
    with open(master_verified_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MASTER_SHEET_COLUMNS)
        w.writeheader()
        w.writerows(all_safe)

    # Breakdown by source tab, gateway, and verification status
    by_tab = {}
    gateways = {}
    statuses = {}
    named_safe_count = 0

    for r in all_brand_new:
        gw = r.get("Mail Gateway", "unknown")
        if gw == "free_webmail":
            continue
        src = _extract_source_tab(r)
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

    # Sync updated 'Brand New Uncontacted Leads' tab to our NEW Master Google Sheet
    print(f"[Sheets Sync] Updating 'Brand New Uncontacted Leads' ({len(all_brand_new)} rows, {len(all_safe)} verified TRUE) in {NEW_MASTER_SPREADSHEET_ID}...", flush=True)
    mat_brand_new = [MASTER_SHEET_COLUMNS] + [[str(r.get(c, "")) for c in MASTER_SHEET_COLUMNS] for r in all_brand_new]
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
                        "values": mat_brand_new,
                    },
                }
            ],
            "sync_response_to_workbench": False,
        },
    )

    report = {
        "total_brand_new_corporate_evaluated": sum(v["total_corp"] for v in by_tab.values()),
        "total_verified_safe_to_send": len(all_safe),
        "total_named_decision_makers_safe": named_safe_count,
        "gateways_fingerprinted": gateways,
        "verification_results_breakdown": statuses,
        "by_source_tab": by_tab,
        "master_verified_csv": str(master_verified_csv),
    }
    with open(CACHE_DIR / "global_wave_verification_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"[COMPLETE] Total Brand-New Corporate Verified Safe-To-Send: {len(all_safe)} (including {named_safe_count} Named Decision-Makers)!")
    print(json.dumps(report["verification_results_breakdown"], indent=2))
    return report


if __name__ == "__main__":
    run_global_wave()
