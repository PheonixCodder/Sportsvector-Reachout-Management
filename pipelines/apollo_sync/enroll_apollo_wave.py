"""Live Apollo Bulk Contact Upload & Sequence Enrollment Runner via Repo-Scoped Composio MCP.

Implements SPEC-04 (`specs/04-apollo-sequence-operations.md`) and ADR-008:
  1. Uses Repo-Scoped Composio Apollo (`ca_ituR79yS29D9` authenticated as `sales@sportsvector.co`):
     - Exclusive Sender Mailbox (`sales@sportsvector.co`): `6b0175ccab5430002047ffec`
     - Sequence 1 (`Seq 1: Vector Academy — Brand New Sports Academies (Cold 5-Step)`): `6b02f52f9d50b10018d555e1` (`25/day`)
     - Sequence 2 (`Seq 2: Vector Academy — Contacted 1x Follow-Up & Demo Video Offer (4-Step)`): `6b02f52e67a65f000c264494` (`25/day`)
  2. Populates all 13 custom personalization fields (`typed_custom_fields`) on every contact:
     - `Sport Vertical`, `Program Highlights`, `Custom Pain Opener`
     - `Step_1_Subject`, `Step_1_Body` ... `Step_5_Subject`, `Step_5_Body`
  3. Bulk-creates contacts (`APOLLO_CREATE_BULK_CONTACTS` with `run_dedupe=True`, up to 50 per call)
     and enrolls the first wave (`--seq1-enroll-limit` and `--seq2-enroll-limit`) into Sequence 1 and Sequence 2
     via `APOLLO_ADD_CONTACTS_TO_SEQUENCE` strictly from `sales@sportsvector.co` (`6b0175ccab5430002047ffec`).
  4. Records all created Apollo Contact IDs and Sequence Enrollment statuses back to the local CSVs and
     the Read/Write Master Google Sheet (`1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw`).
"""
import argparse
import csv
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from composio_sync.workspace_manager import call_composio_mcp
from config.settings import CACHE_DIR, ENRICHED_DIR, MASTER_SHEET_COLUMNS, VERIFIED_BATCHES_DIR
from enrichment.upgrade_generic_emails import GENERIC_PREFIXES, is_valid_human_name

NEW_MASTER_SPREADSHEET_ID = "1imgCd-TzL2m9xyiCYN-7k6F29v7dX4EllJM8OPvZmsw"
APOLLO_EMAIL_ACCOUNT_ID = "6b0175ccab5430002047ffec"  # sales@sportsvector.co
APOLLO_USER_ID = "6b0175cdab5430002048013e"           # Sales Vector
SEQ1_ID = "6b02f52f9d50b10018d555e1"                  # Seq 1: Brand New Sports Academies (Cold 5-Step)
SEQ2_ID = "6b02f52e67a65f000c264494"                  # Seq 2: Contacted 1x Follow-Up & Demo Video Offer (4-Step)

CUSTOM_FIELD_IDS = {
    "Sport Vertical": "6b02f4fc436cc1001bdd52ae",
    "Program Highlights": "6b02f4fc54a62500148c3d3b",
    "Custom Pain Opener": "6b02f4fc9d50b10018d55399",
    "Step_1_Subject": "6b02f4fc696742005b3d8b8a",
    "Step_1_Body": "6b02f4fc0d46ce001c2fa7aa",
    "Step_2_Subject": "6b02f4fc436cc1001bdd52b0",
    "Step_2_Body": "6b02f4fc67a65f000c2642db",
    "Step_3_Subject": "6b02f4fcb49932001c215db1",
    "Step_3_Body": "6b02f4fd67a65f000c2642dd",
    "Step_4_Subject": "6b02f4fdb49932001c215db3",
    "Step_4_Body": "6b02f4fd8035170014357872",
    "Step_5_Subject": "6b02f4fd0d46ce001c2fa7ac",
    "Step_5_Body": "6b02f4fd436cc1001bdd52b2",
    "Step_6_Subject": "6b0eb3619d15fd001c18c981",
    "Step_6_Body": "6b0eb365c246e20018df7a8f",
}


def priority_sort_key(rec: dict) -> tuple:
    """Sort leads so Named Decision-Makers + Direct Personal Inboxes + MENA/Cricket/Padel/High-Fit go first."""
    em = (rec.get("Email") or "").strip().lower()
    local = em.split("@", 1)[0] if "@" in em else ""
    is_personal = 0 if local not in GENERIC_PREFIXES else 1
    has_named = 0 if is_valid_human_name(rec.get("Full Name", "")) else 1
    sp = rec.get("Sport Vertical", "Football")
    sp_prio = 0 if sp in ("Cricket", "Padel") else 1
    return (has_named, is_personal, sp_prio, rec.get("Company Name", ""))


def build_apollo_contact_payload(rec: dict, label_name: str) -> dict:
    typed_fields = {}
    for k, fid in CUSTOM_FIELD_IDS.items():
        val = (rec.get(k) or "").strip()
        if val:
            typed_fields[fid] = val

    f_name = (rec.get("First Name") or "Academy").strip()
    l_name = (rec.get("Last Name") or "Leadership").strip()
    payload = {
        "first_name": f_name,
        "last_name": l_name,
        "title": (rec.get("Title") or "Academy Director").strip(),
        "email": (rec.get("Email") or "").strip().lower(),
        "organization_name": (rec.get("Company Name") or "").strip(),
        "owner_id": APOLLO_USER_ID,
        "append_label_names": [label_name, f"Sport: {rec.get('Sport Vertical', 'Football')}"],
        "typed_custom_fields": typed_fields,
    }
    phone = (rec.get("Phone") or "").strip()
    if phone:
        payload["phone"] = phone
    loc = (rec.get("City & Country") or "").strip()
    if loc:
        payload["present_raw_address"] = loc
    return payload


def bulk_create_and_enroll(
    records: list[dict],
    sequence_id: str,
    label_name: str,
    enroll_limit: int,
    chunk_size: int = 2,
    already_enrolled_emails: set[str] | None = None,
) -> dict:
    """Upload contacts to Apollo with 5-Layer `typed_custom_fields` and enroll up to `enroll_limit` into `sequence_id`."""
    sorted_recs = sorted(records, key=priority_sort_key)
    target_recs = [
        r for r in sorted_recs[:enroll_limit]
        if not already_enrolled_emails or (r.get("Email") or "").strip().lower() not in already_enrolled_emails
    ]

    created_map: dict[str, str] = {}  # email -> apollo_contact_id
    enrolled_ids: list[str] = []
    skipped_ids: list[str] = []
    enrollment_errors: list[str] = []

    chunks = [target_recs[s : s + chunk_size] for s in range(0, len(target_recs), chunk_size)]

    def _create_chunk(b_idx: int, chunk: list[dict]) -> tuple[dict[str, str], list[str]]:
        c_map: dict[str, str] = {}
        errs: list[str] = []
        contacts_arg = [build_apollo_contact_payload(r, label_name) for r in chunk]
        resp = call_composio_mcp(
            "COMPOSIO_MULTI_EXECUTE_TOOL",
            {
                "tools": [
                    {
                        "tool_slug": "APOLLO_CREATE_BULK_CONTACTS",
                        "arguments": {
                            "contacts": contacts_arg,
                            "run_dedupe": True,
                        },
                    }
                ],
                "sync_response_to_workbench": False,
            },
        )
        res_item = resp.get("data", {}).get("results", [{}])[0].get("response", {})
        if res_item.get("successful"):
            try:
                r_data = res_item.get("data") or res_item.get("data_preview") or {}
                for c_obj in (r_data.get("created_contacts") or []) + (r_data.get("existing_contacts") or []):
                    if not isinstance(c_obj, dict):
                        continue
                    cid = c_obj.get("id")
                    cem = (c_obj.get("email") or "").strip().lower()
                    if cid and cem:
                        c_map[cem] = cid
            except Exception as e:
                errs.append(f"bulk_create_error: {e}")
            if c_map:
                return c_map, errs

        # Automatic Fallback when `bulk_create` hits its 600 calls/day limit:
        # Use `APOLLO_CREATE_CONTACT` + `APOLLO_UPDATE_CONTACT` (with `typed_custom_fields`)
        for c_payload in contacts_arg:
            cem = c_payload["email"]
            cr_resp = call_composio_mcp(
                "COMPOSIO_MULTI_EXECUTE_TOOL",
                {
                    "tools": [
                        {
                            "tool_slug": "APOLLO_CREATE_CONTACT",
                            "arguments": {
                                "first_name": c_payload["first_name"],
                                "last_name": c_payload["last_name"],
                                "title": c_payload["title"],
                                "email": cem,
                                "organization_name": c_payload["organization_name"],
                                "present_raw_address": c_payload.get("present_raw_address", ""),
                            },
                        }
                    ],
                    "sync_response_to_workbench": False,
                },
            )
            cr_item = cr_resp.get("data", {}).get("results", [{}])[0].get("response", {})
            cr_data = cr_item.get("data") or cr_item.get("data_preview") or {}
            cid = cr_data.get("id") or (cr_data.get("contact") or {}).get("id")
            if cid:
                call_composio_mcp(
                    "COMPOSIO_MULTI_EXECUTE_TOOL",
                    {
                        "tools": [
                            {
                                "tool_slug": "APOLLO_UPDATE_CONTACT",
                                "arguments": {
                                    "contact_id": cid,
                                    "label_names": c_payload.get("append_label_names", []),
                                    "typed_custom_fields": c_payload.get("typed_custom_fields", {}),
                                },
                            }
                        ],
                        "sync_response_to_workbench": False,
                    },
                )
                c_map[cem] = cid
            else:
                errs.append(f"single_create_failed:{cem}")
        return c_map, errs

    with ThreadPoolExecutor(max_workers=2) as pool:
        futs = {pool.submit(_create_chunk, idx, ch): idx for idx, ch in enumerate(chunks)}
        done = 0
        for fut in as_completed(futs):
            c_map, errs = fut.result()
            created_map.update(c_map)
            enrollment_errors.extend(errs)
            done += 1
            if done % 25 == 0 or done == len(chunks):
                print(
                    f"  [{label_name}] Created/Matched {len(created_map)} contacts across {done}/{len(chunks)} chunks...",
                    flush=True,
                )

    # Batch-enroll up to 50 contact IDs per single `APOLLO_ADD_CONTACTS_TO_SEQUENCE` call
    # so we stay far below Apollo's 200 calls/hour limit on `add_contact_ids`!
    all_cids = list(created_map.values())
    for e_start in range(0, len(all_cids), 50):
        cid_batch = all_cids[e_start : e_start + 50]
        enr_resp = {}
        for attempt in range(4):
            enr_resp = call_composio_mcp(
                "COMPOSIO_MULTI_EXECUTE_TOOL",
                {
                    "tools": [
                        {
                            "tool_slug": "APOLLO_ADD_CONTACTS_TO_SEQUENCE",
                            "arguments": {
                                "sequence_id": sequence_id,
                                "emailer_campaign_id": sequence_id,
                                "contact_ids": cid_batch,
                                "send_email_from_email_account_id": APOLLO_EMAIL_ACCOUNT_ID,
                                "user_id": APOLLO_USER_ID,
                                "sequence_unverified_email": True,
                                "sequence_active_in_other_campaigns": False,
                                "sequence_finished_in_other_campaigns": False,
                            },
                        }
                    ],
                    "sync_response_to_workbench": False,
                },
            )
            res0 = enr_resp.get("data", {}).get("results", [{}])[0].get("response", {})
            if res0.get("successful"):
                break
            time.sleep(2.5 * (attempt + 1))

        try:
            res0 = enr_resp.get("data", {}).get("results", [{}])[0].get("response", {})
            if res0.get("successful"):
                edata = res0.get("data") or res0.get("data_preview") or {}
                enrolled_ids.extend(cid_batch)
                sk = edata.get("skipped_contact_ids") or {}
                if sk:
                    skipped_ids.append(json.dumps(sk))
            else:
                enrollment_errors.append(json.dumps(res0.get("error") or res0))
        except Exception as e:
            enrollment_errors.append(f"enroll_parse_error: {e}")

    return {
        "sequence_id": sequence_id,
        "label_name": label_name,
        "target_count": len(target_recs),
        "created_or_matched_contacts": len(created_map),
        "enrolled_contacts_count": len(enrolled_ids),
        "created_email_to_id": created_map,
        "skipped_info": skipped_ids[:30],
        "errors": enrollment_errors[:20],
    }


def run_wave_enrollment(seq1_limit: int = 100, seq2_limit: int = 100) -> dict:
    t0 = time.time()
    seq1_csv = VERIFIED_BATCHES_DIR / "seq1_brand_new_350_apollo_import.csv"
    seq2_csv = VERIFIED_BATCHES_DIR / "seq2_followup_433_apollo_import.csv"

    with open(seq1_csv, "r", encoding="utf-8-sig") as f:
        seq1_rows = list(csv.DictReader(f))
    with open(seq2_csv, "r", encoding="utf-8-sig") as f:
        seq2_rows = list(csv.DictReader(f))

    tab1_path = ENRICHED_DIR / "01_brand_new_uncontacted_leads.csv"
    tab2_path = ENRICHED_DIR / "02_contacted_once_followup_queue.csv"
    with open(tab1_path, "r", encoding="utf-8-sig") as f:
        tab1_rows = list(csv.DictReader(f))
    with open(tab2_path, "r", encoding="utf-8-sig") as f:
        tab2_rows = list(csv.DictReader(f))

    already_s1 = {
        (r.get("Email") or "").strip().lower()
        for r in tab1_rows
        if "Enrolled Seq 1" in (r.get("Apollo Status") or "")
    }
    already_s2 = {
        (r.get("Email") or "").strip().lower()
        for r in tab2_rows
        if "Enrolled Seq 2" in (r.get("Apollo Status") or "")
    }

    print(
        f"[Wave Enrollment] Uploading & enrolling up to {seq1_limit} Brand-New leads into Seq 1 ({SEQ1_ID}, {len(already_s1)} already enrolled) "
        f"and up to {seq2_limit} Follow-Up leads into Seq 2 ({SEQ2_ID}, {len(already_s2)} already enrolled)...",
        flush=True,
    )

    res1 = bulk_create_and_enroll(
        seq1_rows,
        sequence_id=SEQ1_ID,
        label_name="Seq 1 Brand New",
        enroll_limit=seq1_limit,
        chunk_size=2,
        already_enrolled_emails=already_s1,
    )
    res2 = bulk_create_and_enroll(
        seq2_rows,
        sequence_id=SEQ2_ID,
        label_name="Seq 2 Follow-Up",
        enroll_limit=seq2_limit,
        chunk_size=2,
        already_enrolled_emails=already_s2,
    )

    s1_map = res1["created_email_to_id"]
    s2_map = res2["created_email_to_id"]

    for r in tab1_rows:
        em = (r.get("Email") or "").strip().lower()
        if em in s1_map:
            r["Apollo Status"] = f"Enrolled Seq 1 ({SEQ1_ID}) | Contact: {s1_map[em]}"

    for r in tab2_rows:
        em = (r.get("Email") or "").strip().lower()
        if em in s2_map:
            r["Apollo Status"] = f"Enrolled Seq 2 ({SEQ2_ID}) | Contact: {s2_map[em]}"

    for p, rl in ((tab1_path, tab1_rows), (tab2_path, tab2_rows)):
        with open(p, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=MASTER_SHEET_COLUMNS)
            w.writeheader()
            w.writerows(rl)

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

    summary = {
        "elapsed_seconds": round(time.time() - t0, 2),
        "sender_email": "sales@sportsvector.co",
        "apollo_email_account_id": APOLLO_EMAIL_ACCOUNT_ID,
        "seq1_result": {k: v for k, v in res1.items() if k != "created_email_to_id"},
        "seq2_result": {k: v for k, v in res2.items() if k != "created_email_to_id"},
    }
    with open(CACHE_DIR / "apollo_wave1_enrollment_report.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Enroll Wave 1 verified contacts into Apollo Sequence 1 & Sequence 2")
    ap.add_argument("--seq1-limit", type=int, default=100, help="Number of top Seq 1 leads to upload & enroll")
    ap.add_argument("--seq2-limit", type=int, default=100, help="Number of top Seq 2 leads to upload & enroll")
    args = ap.parse_args()
    run_wave_enrollment(seq1_limit=args.seq1_limit, seq2_limit=args.seq2_limit)
