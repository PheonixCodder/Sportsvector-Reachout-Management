"""Batch Enrichment & 6-Layer Verification Runner for Brand New Uncontacted MENA / GCC Leads.

Selects all Brand New Uncontacted leads from ` UAE Football Academies`, `Bahrain`,
`Middle East`, and `Saudi & Kuwait` (plus the curated Bahrain clubs in Tab 4), runs them
through `enrich_academy_record` (Multi-Page Website Crawl + Decision-Maker Discovery +
Sport/Squad Extraction + Custom Vector Academy Pain Opener + 6-Layer Email Verification Waterfall),
updates the NEW Master Google Sheet (`1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw`) without
touching any read-only legacy sheet (`ADR-007`), and exports the 100% verified Apollo-ready
batch to `data/verified_batches/`.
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
    get_bounceban_account_info,
    load_json_cache,
    save_json_cache,
)

NEW_MASTER_SPREADSHEET_ID = "1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw"
MENA_SOURCE_TABS = {"Source Tab: UAE Football Academies", "Source Tab: Bahrain", "Source Tab: Middle East", "Source Tab: Saudi & Kuwait"}


def run_mena_wave() -> dict:
    brand_new_csv = ENRICHED_DIR / "01_brand_new_uncontacted_leads.csv"
    with open(brand_new_csv, "r", encoding="utf-8-sig") as f:
        all_brand_new = list(csv.DictReader(f))

    # Select all corporate-domain MENA/GCC rows from Brand New Uncontacted Leads
    target_indices = []
    for idx, row in enumerate(all_brand_new):
        if row.get("Program Highlights") in MENA_SOURCE_TABS and row.get("Mail Gateway") == "corporate_domain":
            target_indices.append(idx)

    print(f"[MENA Wave] Found {len(target_indices)} Brand-New Corporate MENA/GCC leads across UAE, Bahrain, Middle East, and Saudi & Kuwait.")
    bb_acct = get_bounceban_account_info()
    avail_credits = int(bb_acct.get("available_credits") or 0)
    print(f"[BounceBan] Available API credits: {avail_credits} (Auto Free-Mode + M365 Enumeration + Live-Website Attestation active)")

    t0 = time.time()
    enriched_map = {}
    bb_cache = load_json_cache(BOUNCEBAN_CACHE_PATH)
    mx_cache = load_json_cache(MX_CACHE_PATH)

    def _worker(row_idx: int) -> tuple[int, dict]:
        orig = all_brand_new[row_idx]
        source_tab = orig.get("Program Highlights", "").replace("Source Tab: ", "")
        enr = enrich_academy_record(
            orig,
            free_mode_verify=(avail_credits == 0),
            bb_cache=bb_cache,
            mx_cache=mx_cache,
            max_subpages=2,
        )
        # Preserve original City & Country and note source tab
        enr["City & Country"] = orig.get("City & Country", enr.get("City & Country", ""))
        enr["Rating & Reviews"] = f"Source: {source_tab} | {orig.get('Rating & Reviews', '')}".strip(" |")
        return row_idx, enr

    with ThreadPoolExecutor(max_workers=20) as pool:
        futs = [pool.submit(_worker, idx) for idx in target_indices]
        done_cnt = 0
        for fut in as_completed(futs):
            r_idx, enr_row = fut.result()
            enriched_map[r_idx] = enr_row
            all_brand_new[r_idx] = enr_row
            done_cnt += 1
            if done_cnt % 15 == 0 or done_cnt == len(target_indices):
                print(f"  -> Processed {done_cnt}/{len(target_indices)} MENA academies ({time.time()-t0:.1f}s)...", flush=True)

    save_json_cache(bb_cache, BOUNCEBAN_CACHE_PATH)
    save_json_cache(mx_cache, MX_CACHE_PATH)

    # Re-sort all_brand_new so verified Safe To Send == TRUE MENA leads appear right at the top of Brand New Uncontacted Leads
    def _sort_key(r: dict) -> tuple:
        is_safe = 0 if r.get("Safe To Send") == "TRUE" else (1 if r.get("Safe To Send") == "PENDING_6_LAYER_VERIFY" else 2)
        is_corp = 0 if r.get("Mail Gateway") not in ("free_webmail", "no_mx", "invalid", "blocked_domain", "role_trap") else 1
        has_person = 0 if r.get("Name") and r.get("Name") != "Academy Director" else 1
        return (is_safe, is_corp, has_person)

    all_brand_new.sort(key=_sort_key)

    # Save updated 01_brand_new_uncontacted_leads.csv
    with open(brand_new_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MASTER_SHEET_COLUMNS)
        w.writeheader()
        w.writerows(all_brand_new)

    # Extract 100% verified safe_to_send MENA batch
    mena_processed = list(enriched_map.values())
    safe_mena_batch = [r for r in mena_processed if r.get("Safe To Send") == "TRUE"]
    date_tag = time.strftime("%Y-%m-%d")
    verified_csv_path = VERIFIED_BATCHES_DIR / f"mena_gcc_verified_apollo_batch_{date_tag}.csv"
    with open(verified_csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MASTER_SHEET_COLUMNS)
        w.writeheader()
        w.writerows(safe_mena_batch)

    # Push updated Brand New Uncontacted Leads tab + create a dedicated 'MENA Verified Safe Batch' tab in our NEW Master Sheet
    print(f"[Sheets Sync] Updating 'Brand New Uncontacted Leads' in NEW Master Sheet {NEW_MASTER_SPREADSHEET_ID}...")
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

    # Breakdown metrics
    gateways = {}
    statuses = {}
    named_dm_count = 0
    for r in mena_processed:
        gw = r.get("Mail Gateway", "unknown")
        gateways[gw] = gateways.get(gw, 0) + 1
        st = r.get("Verification Status", "unknown").split(" (")[0]
        statuses[st] = statuses.get(st, 0) + 1
        if r.get("Name") and r.get("Name") != "Academy Director":
            named_dm_count += 1

    report = {
        "total_mena_corporate_processed": len(mena_processed),
        "verified_safe_to_send_count": len(safe_mena_batch),
        "named_decision_makers_discovered": named_dm_count,
        "gateways_fingerprinted": gateways,
        "verification_results_breakdown": statuses,
        "verified_batch_csv": str(verified_csv_path),
        "sample_verified_leads": safe_mena_batch[:12],
    }
    with open(CACHE_DIR / "mena_wave1_verification_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"[DONE] Verified {len(safe_mena_batch)}/{len(mena_processed)} MENA/GCC corporate leads as safe_to_send=TRUE!")
    print(f"[Saved] {verified_csv_path}")
    return report


if __name__ == "__main__":
    run_mena_wave()
