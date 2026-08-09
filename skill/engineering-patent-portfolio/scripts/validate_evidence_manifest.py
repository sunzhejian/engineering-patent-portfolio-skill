#!/usr/bin/env python3
"""Validate evidence paths, truth labels, claim usage, and SHA-256 hashes."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path


FIELDS = ["evidence_id", "type", "status", "source_path", "sha256", "claim_ids", "description"]
ALLOWED_TYPES = {"code", "test", "log", "dataset", "image", "drawing", "simulation", "document", "other"}
ALLOWED_STATUSES = {"implemented", "tested", "simulation", "planned", "unknown"}
FILE_REQUIRED = {"implemented", "tested", "simulation"}
NON_CLAIM_STATUSES = {"planned", "unknown"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--project-root", type=Path, help="Base for relative source_path values")
    parser.add_argument("--write-hashes", action="store_true", help="Fill missing SHA-256 values")
    parser.add_argument("--report", type=Path)
    return parser.parse_args()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def split_claims(value: str) -> list[str]:
    return [item.strip() for item in value.replace(",", ";").split(";") if item.strip()]


def main() -> int:
    args = parse_args()
    manifest = args.manifest.resolve()
    if not manifest.is_file():
        raise SystemExit(f"Manifest not found: {manifest}")
    project_root = (args.project_root or manifest.parent.parent).resolve()

    with manifest.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing_fields = [field for field in FIELDS if field not in (reader.fieldnames or [])]
        if missing_fields:
            raise SystemExit(f"Missing columns: {', '.join(missing_fields)}")
        rows = [{field: (row.get(field) or "").strip() for field in FIELDS} for row in reader]

    errors: list[str] = []
    warnings: list[str] = []
    seen_ids: set[str] = set()
    changed = False
    verified_files = 0

    for line_number, row in enumerate(rows, start=2):
        evidence_id = row["evidence_id"]
        prefix = f"line {line_number} ({evidence_id or 'missing id'})"
        if not evidence_id:
            errors.append(f"{prefix}: evidence_id is required")
        elif evidence_id in seen_ids:
            errors.append(f"{prefix}: duplicate evidence_id")
        seen_ids.add(evidence_id)

        if row["type"] not in ALLOWED_TYPES:
            errors.append(f"{prefix}: invalid type {row['type']!r}")
        status = row["status"]
        if status not in ALLOWED_STATUSES:
            errors.append(f"{prefix}: invalid status {status!r}")
        claims = split_claims(row["claim_ids"])
        if status in NON_CLAIM_STATUSES and claims:
            errors.append(f"{prefix}: {status} evidence cannot support claims {claims}")
        if not row["description"]:
            warnings.append(f"{prefix}: description is empty")

        source_value = row["source_path"]
        if status in FILE_REQUIRED and not source_value:
            errors.append(f"{prefix}: source_path is required for status {status}")
            continue
        if not source_value:
            continue

        source = Path(source_value)
        if source.is_absolute():
            errors.append(f"{prefix}: source_path must be project-relative")
            continue
        source = (project_root / source).resolve()
        try:
            source.relative_to(project_root)
        except ValueError:
            errors.append(f"{prefix}: source_path escapes project root")
            continue
        if not source.is_file():
            errors.append(f"{prefix}: evidence file not found: {source_value}")
            continue

        actual_hash = sha256(source)
        verified_files += 1
        supplied_hash = row["sha256"].lower()
        if supplied_hash and supplied_hash != actual_hash:
            errors.append(f"{prefix}: SHA-256 mismatch")
        elif not supplied_hash and args.write_hashes:
            row["sha256"] = actual_hash
            changed = True
        elif not supplied_hash:
            warnings.append(f"{prefix}: SHA-256 is missing; rerun with --write-hashes")

    if changed:
        with manifest.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)

    result = {
        "manifest": str(manifest),
        "project_root": str(project_root),
        "row_count": len(rows),
        "verified_file_count": verified_files,
        "hashes_written": changed,
        "errors": errors,
        "warnings": warnings,
        "ok": not errors,
    }
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
