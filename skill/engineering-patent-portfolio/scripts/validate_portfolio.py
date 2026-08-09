#!/usr/bin/env python3
"""Validate an evidence-backed patent portfolio workspace and write hashes."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


OFFICE_MATH_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
REQUIRED_DESCRIPTION_HEADINGS = ["技术领域", "背景技术", "发明内容", "附图说明", "具体实施方式"]
NON_CLAIM_STATUSES = {"planned", "unknown"}
STRONG_EVIDENCE_STATUSES = {"implemented", "tested"}
TEXT_SUFFIXES = {".md", ".txt", ".csv", ".json", ".yaml", ".yml", ".xml", ".py", ".js", ".ts", ".tsx"}
SECRET_PATTERNS = {
    "OpenAI-like key": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    "AWS access key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "Google API key": re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"),
    "private key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "assigned secret": re.compile(
        r"(?i)\b(?:password|passwd|api[_-]?key|access[_-]?token|session[_-]?secret)\b\s*[:=]\s*[\"'][^\"'\s{}]{8,}[\"']"
    ),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--report", type=Path)
    return parser.parse_args()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return [{key: (value or "").strip() for key, value in row.items()} for row in csv.DictReader(handle)]


def split_ids(value: str) -> list[str]:
    return [item.strip() for item in value.replace(",", ";").split(";") if item.strip()]


def claims_from_markdown(text: str) -> dict[int, str]:
    claims: dict[int, str] = {}
    for match in re.finditer(r"(?m)^\s*(\d+)\.\s+(.+?)(?=\n\s*\d+\.\s+|\Z)", text, re.S):
        claims[int(match.group(1))] = re.sub(r"\s+", " ", match.group(2)).strip()
    return claims


def compact_length(text: str) -> int:
    text = re.sub(r"(?m)^#.*$", "", text)
    return len(re.sub(r"\s+", "", text))


def omml_count(path: Path) -> int:
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
    return len(root.findall(f".//{{{OFFICE_MATH_NS}}}oMath"))


def main() -> int:
    args = parse_args()
    root = args.workspace.resolve()
    errors: list[str] = []
    warnings: list[str] = []
    spec_path = root / "portfolio-spec.json"
    manifest_path = root / "evidence" / "evidence-manifest.csv"
    if not spec_path.is_file():
        raise SystemExit(f"Missing {spec_path}")
    if not manifest_path.is_file():
        raise SystemExit(f"Missing {manifest_path}")

    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    candidates = spec.get("portfolio", {}).get("candidates", [])
    if not candidates:
        errors.append("portfolio-spec.json has no candidates")

    evidence_rows = read_csv(manifest_path)
    evidence: dict[str, dict[str, str]] = {}
    for row in evidence_rows:
        evidence_id = row.get("evidence_id", "")
        if not evidence_id:
            errors.append("evidence manifest contains a row without evidence_id")
        elif evidence_id in evidence:
            errors.append(f"duplicate evidence ID {evidence_id}")
        evidence[evidence_id] = row
        if row.get("status") in NON_CLAIM_STATUSES and split_ids(row.get("claim_ids", "")):
            errors.append(f"{evidence_id}: {row.get('status')} evidence is assigned to a claim")

    candidate_results = []
    for candidate in candidates:
        candidate_id = str(candidate.get("id", "")).strip()
        if not candidate_id:
            errors.append("candidate without id")
            continue
        candidate_dir = root / "candidates" / candidate_id
        required_files = {
            "claims": candidate_dir / "claims.md",
            "description": candidate_dir / "description.md",
            "abstract": candidate_dir / "abstract.md",
            "figure_plan": candidate_dir / "figures" / "figure-plan.md",
            "equations": candidate_dir / "equations" / "equations.json",
            "claim_map": candidate_dir / "claim-evidence.csv",
        }
        for label, path in required_files.items():
            if not path.is_file():
                errors.append(f"{candidate_id}: missing {label}: {path.relative_to(root)}")
        if any(not path.is_file() for path in required_files.values()):
            continue

        claims_text = required_files["claims"].read_text(encoding="utf-8")
        claims = claims_from_markdown(claims_text)
        if not claims:
            errors.append(f"{candidate_id}: no numbered claims")
        elif sorted(claims) != list(range(1, len(claims) + 1)):
            errors.append(f"{candidate_id}: claim numbers must be consecutive from 1")
        for claim_id, claim_text in claims.items():
            chinese = re.search(r"根据权利要求(\d+)(?:至(\d+))?", claim_text)
            english = re.search(r"(?i)according to claim\s+(\d+)", claim_text)
            dependency = chinese or english
            if dependency:
                start = int(dependency.group(1))
                end = int(dependency.group(2) or start) if chinese else start
                if start >= claim_id or end >= claim_id or start > end:
                    errors.append(f"{candidate_id}: invalid dependency in claim {claim_id}")

        description = required_files["description"].read_text(encoding="utf-8")
        for heading in REQUIRED_DESCRIPTION_HEADINGS:
            if heading not in description:
                errors.append(f"{candidate_id}: description missing heading {heading}")

        abstract = required_files["abstract"].read_text(encoding="utf-8")
        abstract_length = compact_length(abstract)
        if abstract_length > 300:
            errors.append(f"{candidate_id}: abstract has {abstract_length} compact characters; limit check failed")

        figure_plan = required_files["figure_plan"].read_text(encoding="utf-8")
        if not re.search(r"图\s*1|Figure\s*1", figure_plan, re.I):
            errors.append(f"{candidate_id}: figure plan has no Figure 1")
        editable_figures = sorted((candidate_dir / "figures").glob("*.svg")) + sorted(
            (candidate_dir / "figures").glob("*.drawio")
        )
        if not editable_figures:
            errors.append(f"{candidate_id}: no editable SVG or Draw.io figure source")
        for figure_path in editable_figures:
            if figure_path.suffix.lower() == ".svg":
                try:
                    ET.parse(figure_path)
                except ET.ParseError as exc:
                    errors.append(f"{candidate_id}: invalid SVG {figure_path.name}: {exc}")

        mapping_rows = read_csv(required_files["claim_map"])
        mapped_claims: set[int] = set()
        independent_strong = False
        for row in mapping_rows:
            raw_claim_id = row.get("claim_id", "")
            try:
                claim_id = int(raw_claim_id)
            except ValueError:
                errors.append(f"{candidate_id}: invalid claim_id in claim-evidence.csv: {raw_claim_id!r}")
                continue
            mapped_claims.add(claim_id)
            ids = split_ids(row.get("evidence_ids", ""))
            if not ids:
                errors.append(f"{candidate_id}: claim {claim_id} limitation has no evidence IDs")
            for evidence_id in ids:
                item = evidence.get(evidence_id)
                if item is None:
                    errors.append(f"{candidate_id}: claim {claim_id} references unknown evidence {evidence_id}")
                    continue
                status = item.get("status")
                if status in NON_CLAIM_STATUSES:
                    errors.append(f"{candidate_id}: claim {claim_id} uses {status} evidence {evidence_id}")
                if claim_id == 1 and status in STRONG_EVIDENCE_STATUSES:
                    independent_strong = True
        for claim_id in claims:
            if claim_id not in mapped_claims:
                errors.append(f"{candidate_id}: claim {claim_id} has no claim-evidence mapping")
        if 1 in claims and not independent_strong:
            errors.append(f"{candidate_id}: independent claim lacks implemented or tested evidence")

        equation_payload = json.loads(required_files["equations"].read_text(encoding="utf-8"))
        equations = equation_payload.get("equations", []) if isinstance(equation_payload, dict) else equation_payload
        if not isinstance(equations, list):
            errors.append(f"{candidate_id}: equations.json must contain a list")
            equations = []
        equation_docx = candidate_dir / "equations" / "equations.docx"
        if equations:
            formula_keys = {"id", "mathml", "symbols", "basis", "verification", "boundary", "evidence_ids"}
            for index, equation in enumerate(equations, start=1):
                missing = sorted(key for key in formula_keys if not equation.get(key))
                if missing:
                    errors.append(f"{candidate_id}: equation {index} missing {missing}")
            if not equation_docx.is_file():
                errors.append(f"{candidate_id}: native equation DOCX is missing")
            else:
                rendered = omml_count(equation_docx)
                if rendered != len(equations):
                    errors.append(f"{candidate_id}: OMML count {rendered}, expected {len(equations)}")

        candidate_results.append(
            {
                "id": candidate_id,
                "claims": len(claims),
                "abstract_compact_characters": abstract_length,
                "claim_map_rows": len(mapping_rows),
                "equations": len(equations),
                "editable_figures": len(editable_figures),
            }
        )

    for path in root.rglob("*"):
        if not path.is_file() or ".git" in path.parts or "reports" in path.parts or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for label, pattern in SECRET_PATTERNS.items():
            if pattern.search(text):
                errors.append(f"secret scan: {label} in {path.relative_to(root)}")
        if re.search(r"(?m)(?:^|\s)[A-Za-z]:\\", text):
            warnings.append(f"machine-specific Windows path in {path.relative_to(root)}")

    pdf_pages = 0
    pdf_files = list(root.rglob("*.pdf"))
    if pdf_files:
        try:
            from pypdf import PdfReader
        except ImportError:
            warnings.append("pypdf is unavailable; PDF page counts were not checked")
        else:
            for path in pdf_files:
                try:
                    pdf_pages += len(PdfReader(path).pages)
                except Exception as exc:
                    errors.append(f"PDF read failed for {path.relative_to(root)}: {exc}")

    report_path = (args.report or (root / "reports" / "validation.json")).resolve()
    checksum_path = root / "reports" / "SHA256SUMS.txt"
    hash_lines = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or ".git" in path.parts or path.resolve() in {report_path, checksum_path.resolve()}:
            continue
        hash_lines.append(f"{sha256(path)}  {path.relative_to(root).as_posix()}")
    checksum_path.parent.mkdir(parents=True, exist_ok=True)
    checksum_path.write_text("\n".join(hash_lines) + "\n", encoding="utf-8")

    result = {
        "workspace": str(root),
        "candidate_count": len(candidates),
        "evidence_count": len(evidence_rows),
        "pdf_count": len(pdf_files),
        "pdf_pages": pdf_pages,
        "candidates": candidate_results,
        "errors": sorted(set(errors)),
        "warnings": sorted(set(warnings)),
        "ok": not errors,
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
