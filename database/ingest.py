#!/usr/bin/env python3
"""Validate and optionally import a UTF-8 CSV root batch. No network or dependencies."""
import argparse
import csv
import sqlite3
import sys
from pathlib import Path

DB = Path(__file__).resolve().parent / "acl_roots.sqlite3"
REQUIRED = {
    "canonical", "normalized", "radical_count", "radical_1", "radical_2",
    "root_type", "source_code", "evidence_type"
}
ALLOWED_TYPES = {2: "biliteral", 3: "triliteral", 4: "quadriliteral", 5: "quinqueliteral", 6: "hexaliteral"}
ALLOWED_EVIDENCE = {"headword", "explicit_root", "derivative_evidence", "corpus_attestation", "scholarly_analysis"}

def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            raise ValueError("Missing CSV columns: " + ", ".join(sorted(missing)))
        return list(reader)

def validate(rows, con):
    errors, seen = [], set()
    source_codes = {r[0] for r in con.execute("SELECT code FROM sources")}
    for n, row in enumerate(rows, 2):
        label = f"row {n}"
        canonical, normalized = row["canonical"].strip(), row["normalized"].strip()
        if not canonical or not normalized:
            errors.append(f"{label}: canonical and normalized are required")
        if normalized in seen:
            errors.append(f"{label}: duplicate normalized root in batch: {normalized}")
        seen.add(normalized)
        try:
            count = int(row["radical_count"])
        except (ValueError, TypeError):
            errors.append(f"{label}: radical_count must be an integer")
            continue
        if count < 2 or count > 6:
            errors.append(f"{label}: radical_count must be 2..6")
            continue
        radicals = [row.get(f"radical_{i}", "").strip() for i in range(1, 7)]
        if any(not x for x in radicals[:count]) or any(radicals[count:]):
            errors.append(f"{label}: provide exactly {count} radicals")
        root_type = row["root_type"].strip()
        if root_type not in ("other", ALLOWED_TYPES[count]):
            errors.append(f"{label}: root_type must be {ALLOWED_TYPES[count]} or other")
        if row["source_code"].strip() not in source_codes:
            errors.append(f"{label}: unknown source_code {row['source_code']!r}")
        if row["evidence_type"].strip() not in ALLOWED_EVIDENCE:
            errors.append(f"{label}: invalid evidence_type")
        if row.get("source_code2", "").strip():
            if row["source_code2"].strip() not in source_codes:
                errors.append(f"{label}: unknown source_code2 {row['source_code2']!r}")
            if row.get("evidence_type2", "").strip() not in ALLOWED_EVIDENCE:
                errors.append(f"{label}: invalid evidence_type2")
        if row.get("status", "").strip() == "attested":
            if row.get("verified", "").strip() not in ("1", "true", "yes"):
                errors.append(f"{label}: attested requires verified=1")
            if not (row.get("page_ref", "").strip() or row.get("entry_ref", "").strip()):
                errors.append(f"{label}: attested requires page_ref or entry_ref")
    return errors

def import_rows(rows, con, batch_name):
    con.execute("INSERT INTO ingestion_batches(batch_name,source_description,record_count,status) VALUES(?,?,?,'staged')",
                (batch_name, "CSV import via database/ingest.py", len(rows)))
    for row in rows:
        count = int(row["radical_count"])
        radicals = [row.get(f"radical_{i}", "").strip() or None for i in range(1, 7)]
        requested_status = row.get("status", "").strip() or "candidate"
        cur = con.execute("""INSERT INTO roots(canonical,normalized,radical_count,radical_1,radical_2,radical_3,radical_4,radical_5,radical_6,root_type,status,editorial_note)
          VALUES(?,?,?,?,?,?,?,?,?,?, 'candidate', ?)""",
          (row["canonical"].strip(), row["normalized"].strip(), count, *radicals, row["root_type"].strip(), row.get("editorial_note", "").strip() or None))
        root_id = cur.lastrowid
        verified = 1 if row.get("verified", "").strip().lower() in ("1", "true", "yes") else 0
        source_specs = [(row["source_code"], row.get("page_ref", ""), row.get("entry_ref", ""), row["evidence_type"], row.get("verified", ""))]
        if row.get("source_code2", "").strip():
            source_specs.append((row["source_code2"], row.get("page_ref2", ""), row.get("entry_ref2", ""), row.get("evidence_type2", ""), row.get("verified2", "")))
        for code, page, entry, evidence, verified_raw in source_specs:
            verified_value = 1 if verified_raw.strip().lower() in ("1", "true", "yes") else 0
            con.execute("""INSERT INTO root_sources(root_id,source_id,page_ref,entry_ref,evidence_type,quotation_note,verified)
              SELECT ?,id,?,?,?,?,? FROM sources WHERE code=?""",
              (root_id, page.strip() or None, entry.strip() or None, evidence.strip(),
               row.get("quotation_note", "").strip() or None, verified_value, code.strip()))
        if requested_status == "attested":
            con.execute("UPDATE roots SET status='attested' WHERE id=?", (root_id,))
    con.execute("UPDATE ingestion_batches SET status='validated' WHERE batch_name=?", (batch_name,))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--commit", action="store_true", help="write validated rows to the database")
    parser.add_argument("--batch", default=None, help="unique ingestion batch name")
    args = parser.parse_args()
    rows = read_rows(args.csv_file)
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys=ON")
    try:
        errors = validate(rows, con)
        if errors:
            print("\n".join(errors), file=sys.stderr)
            return 2
        print(f"Validated {len(rows)} rows; no records imported.")
        if not args.commit:
            print("Dry run. Add --commit to import.")
            return 0
        batch = args.batch or args.csv_file.stem
        with con:
            import_rows(rows, con, batch)
        print(f"Imported batch: {batch}")
        return 0
    finally:
        con.close()

if __name__ == "__main__":
    raise SystemExit(main())
