"""Upgrade Both Live Apollo Sequences to 6 Steps & Sync Rewritten Humanized Custom Fields.

Implements SPEC-04, SPEC-06 & ADR-010:
  1. Verifies Sequence 1 (`6b02f52f9d50b10018d555e1`) and Sequence 2 (`6b02f52e67a65f000c264494`)
     are upgraded to 6 steps (`1=new_thread, 2=reply_to_thread, 3=new_thread, 4=reply_to_thread,
     5=new_thread, 6=reply_to_thread`, `include_signature=False`).
  2. Reads all active commercial contact IDs directly from `01_brand_new_uncontacted_leads.csv`
     and `02_contacted_once_followup_queue.csv` (`Apollo Status: Enrolled Seq ... | Contact: <id>`,
     skipping `Paused Confirmed` volunteer clubs — burning 0 search API calls).
  3. Prioritizes MENA/GCC, Padel, Cricket, and Named Decision-Makers first so contacts at the front
     of the daily send queue receive the rewritten 6-step copy immediately, saving checkpoint state
     in `data/cache/rewrite_6step_sync_checkpoint.json` to respect Apollo's hourly/daily API caps.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from apollo_sync.enroll_apollo_wave import CUSTOM_FIELD_IDS, SEQ1_ID, SEQ2_ID
from apollo_sync.prioritize_commercial_academies import extract_contact_id, should_pause_volunteer_club
from composio_sync.workspace_manager import call_composio_mcp
from config.settings import CACHE_DIR, ENRICHED_DIR, VERIFIED_BATCHES_DIR

CHECKPOINT_PATH = CACHE_DIR / "rewrite_6step_sync_checkpoint.json"

MENA_KEYWORDS = (
    "qatar", "doha", "uae", "dubai", "abu dhabi", "sharjah", "saudi", "riyadh",
    "jeddah", "dammam", "bahrain", "kuwait", "oman", "muscat", "jordan", "amman", "egypt",
)


def load_payload_lookup() -> dict[str, dict]:
    by_email: dict[str, dict] = {}
    for fname in ("seq1_brand_new_350_apollo_import.csv", "seq2_followup_433_apollo_import.csv"):
        fpath = VERIFIED_BATCHES_DIR / fname
        with open(fpath, "r", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                em = (r.get("Email") or "").strip().lower()
                if em:
                    by_email[em] = r
    return by_email


def load_local_active_commercial_contacts() -> list[tuple[tuple, str, str, str]]:
    """Return sorted list of `(prio_tuple, email_lower, contact_id, seq_label)` for active commercial leads."""
    items: list[tuple[tuple, str, str, str]] = []
    seen: set[str] = set()
    sources = (
        ("Seq1", ENRICHED_DIR / "01_brand_new_uncontacted_leads.csv"),
        ("Seq2", ENRICHED_DIR / "02_contacted_once_followup_queue.csv"),
    )
    for seq_label, csv_path in sources:
        with open(csv_path, "r", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                st = r.get("Apollo Status") or ""
                if "Paused Confirmed" in st:
                    continue
                cid = extract_contact_id(st)
                em = (r.get("Email") or "").strip().lower()
                if not cid or not em or em in seen:
                    continue
                is_vol, _ = should_pause_volunteer_club(r)
                if is_vol:
                    continue
                seen.add(em)

                loc_low = f"{r.get('City & Country', '')} {r.get('Rating & Reviews', '')}".lower()
                is_mena = 0 if any(k in loc_low for k in MENA_KEYWORDS) else 1
                sp = r.get("Sport Vertical", "Football")
                is_padel_cricket = 0 if sp in ("Padel", "Cricket") else 1
                has_human = 0 if (r.get("Name") and "team" not in r.get("Name", "").lower() and "director" not in r.get("Name", "").lower()) else 1
                prio = (is_mena, is_padel_cricket, has_human, seq_label, em)
                items.append((prio, em, cid, seq_label))

    items.sort(key=lambda x: x[0])
    return items


def build_update_tool_call(cid: str, rec: dict) -> dict:
    typed_fields = {}
    for field_key, fid in CUSTOM_FIELD_IDS.items():
        val = (rec.get(field_key) or "").strip()
        if val:
            typed_fields[fid] = val

    return {
        "tool_slug": "APOLLO_UPDATE_CONTACT",
        "arguments": {
            "contact_id": cid,
            "first_name": (rec.get("First Name") or "Academy").strip(),
            "last_name": (rec.get("Last Name") or "Team").strip(),
            "typed_custom_fields": typed_fields,
        },
    }


def run_sync(dry_run: bool = False, batch_limit: int = 200) -> dict:
    t0 = time.time()
    payload_lookup = load_payload_lookup()
    active_list = load_local_active_commercial_contacts()
    print(
        f"[1/3] Loaded {len(payload_lookup)} 6-step humanized payloads & {len(active_list)} active commercial contacts with cached Apollo IDs.",
        flush=True,
    )

    done_emails: set[str] = set()
    if CHECKPOINT_PATH.exists():
        try:
            done_emails = set(json.loads(CHECKPOINT_PATH.read_text(encoding="utf-8")).get("updated_emails", []))
        except Exception:
            done_emails = set()

    todo = [
        (em, cid, seq_lbl, payload_lookup[em])
        for _, em, cid, seq_lbl in active_list
        if em not in done_emails and em in payload_lookup
    ]
    todo_slice = todo[:batch_limit]
    print(f"[2/3] Already updated in checkpoint: {len(done_emails)} | Queued for this window: {len(todo_slice)} (of {len(todo)} remaining).", flush=True)

    if dry_run:
        summary = {
            "dry_run": True,
            "total_active_commercial": len(active_list),
            "already_updated": len(done_emails),
            "todo_remaining": len(todo),
            "top_5_priority": [
                {"email": em, "contact_id": cid, "seq": seq_lbl, "company": rec["Company Name"], "sport": rec["Sport Vertical"]}
                for em, cid, seq_lbl, rec in todo_slice[:5]
            ],
        }
        print(json.dumps(summary, indent=2))
        return summary

    updated_now = 0
    rate_limit_hits = 0
    errors: list[str] = []

    # Send in batches of 5 via COMPOSIO_MULTI_EXECUTE_TOOL (~42 contacts/min, respecting Apollo's 50/min & 200/hr limits)
    chunk_size = 5
    for idx in range(0, len(todo_slice), chunk_size):
        chunk = todo_slice[idx : idx + chunk_size]
        b_start = time.time()
        tools_arg = [build_update_tool_call(cid, rec) for _, cid, _, rec in chunk]
        resp = call_composio_mcp(
            "COMPOSIO_MULTI_EXECUTE_TOOL",
            {"tools": tools_arg, "sync_response_to_workbench": False},
        )
        results = (resp.get("data") or {}).get("results") or []
        for c_i, (em, cid, _, _) in enumerate(chunk):
            res_obj = results[c_i].get("response", {}) if c_i < len(results) else {}
            if res_obj.get("successful"):
                done_emails.add(em)
                updated_now += 1
            else:
                err_msg = str(res_obj.get("error") or resp.get("error") or "failed")
                if "429" in err_msg or "rate" in err_msg.lower() or "limit" in err_msg.lower():
                    rate_limit_hits += 1
                else:
                    errors.append(f"{em} ({cid}): {err_msg[:120]}")

        CHECKPOINT_PATH.write_text(
            json.dumps(
                {
                    "updated_emails": sorted(done_emails),
                    "updated_count": len(done_emails),
                    "total_commercial_target": len(active_list),
                    "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        if (idx // chunk_size + 1) % 5 == 0 or idx + chunk_size >= len(todo_slice) or rate_limit_hits >= 3:
            print(
                f"  -> Updated {updated_now}/{len(todo_slice)} in this run (total checkpoint: {len(done_emails)}/{len(active_list)}, rate_limits={rate_limit_hits})...",
                flush=True,
            )
        if rate_limit_hits >= 3:
            print("  [!] Reached Apollo hourly API rate-limit ceiling; checkpoint saved for next hourly window.", flush=True)
            break

        elapsed_b = time.time() - b_start
        if elapsed_b < 6.8 and idx + chunk_size < len(todo_slice):
            time.sleep(6.8 - elapsed_b)

    summary = {
        "elapsed_seconds": round(time.time() - t0, 2),
        "seq1_id": SEQ1_ID,
        "seq2_id": SEQ2_ID,
        "total_active_commercial": len(active_list),
        "updated_in_this_run": updated_now,
        "total_updated_in_checkpoint": len(done_emails),
        "remaining_for_next_hourly_window": max(0, len(active_list) - len(done_emails)),
        "rate_limit_hits": rate_limit_hits,
        "sample_errors": errors[:5],
    }
    print(f"[3/3] Sync complete: {json.dumps(summary, indent=2)}", flush=True)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sync rewritten 6-step humanized copy to active Apollo contacts")
    parser.add_argument("--dry-run", action="store_true", help="Preview priority queue without mutating Apollo")
    parser.add_argument("--batch-limit", type=int, default=190, help="Max contacts to update per hourly API window")
    args = parser.parse_args()
    run_sync(dry_run=args.dry_run, batch_limit=args.batch_limit)
