"""Prepare & Filter 100% Verified `Safe To Send == TRUE` Batches for Apollo Sequence Enrollment.

Implements SPEC-04 (`specs/04-apollo-sequence-operations.md`):
  Reads an enriched CSV from `data/enriched/`, re-verifies any pending emails through the
  6-Layer Verification Waterfall (`multi_layer_verifier.py`), enforces strict hygiene gates,
  and exports an Apollo-ready batch CSV to `data/verified_batches/`.
"""
import argparse
import csv
import os
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.settings import MASTER_SHEET_COLUMNS, VERIFIED_BATCHES_DIR
from verification.multi_layer_verifier import verify_email_waterfall


def prepare_apollo_verified_batch(input_csv: str, daily_limit: int = 50, free_mode: bool = False) -> tuple[str, list[dict]]:
    with open(input_csv, "r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    safe_batch = []
    seen_emails = set()

    for r in rows:
        em = (r.get("Email") or "").strip().lower()
        if not em or "@" not in em or em in seen_emails:
            continue
        seen_emails.add(em)

        if r.get("Safe To Send") != "TRUE":
            v = verify_email_waterfall(em, website_hint=r.get("Website"), use_bounceban=not free_mode)
            r["Verification Status"] = f"{v.get('result', 'unknown')} ({v.get('score', 0)})"
            r["Safe To Send"] = "TRUE" if v.get("safe_to_send") else "FALSE"
            r["Mail Gateway"] = v.get("gateway", "unknown")

        if r.get("Safe To Send") == "TRUE":
            r["Apollo Status"] = "Ready for Enrollment"
            safe_batch.append(r)
            if len(safe_batch) >= daily_limit:
                break

    out_csv = str(VERIFIED_BATCHES_DIR / f"apollo_verified_batch_{time.strftime('%Y-%m-%d_%H%M%S')}.csv")
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MASTER_SHEET_COLUMNS)
        w.writeheader()
        w.writerows(safe_batch)

    print(f"[READY] Exported {len(safe_batch)} verified safe_to_send academy contacts to {out_csv}")
    return out_csv, safe_batch


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Prepare 100% verified Vector Academy batch for Apollo sequence enrollment")
    ap.add_argument("--input-csv", required=True, help="Path to enriched academy CSV")
    ap.add_argument("--daily-limit", type=int, default=50, help="Maximum verified contacts to include in batch")
    ap.add_argument("--free-mode", action="store_true", help="Use zero-credit Free Mode verification")
    args = ap.parse_args()

    prepare_apollo_verified_batch(args.input_csv, daily_limit=args.daily_limit, free_mode=args.free_mode)
