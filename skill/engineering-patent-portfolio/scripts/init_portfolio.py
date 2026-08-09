#!/usr/bin/env python3
"""Create a neutral evidence-first patent portfolio workspace."""

from __future__ import annotations

import argparse
import csv
import json
from datetime import date
from pathlib import Path


DESCRIPTION_TEMPLATE = """# {candidate_id} Description

> Evidence status: draft. Replace every TODO with verified project facts.

## 技术领域

TODO

## 背景技术

TODO

## 发明内容

### 要解决的技术问题

TODO

### 技术方案

TODO

### 有益效果

TODO; link each effect to a disclosed technical feature and evidence.

## 附图说明

图1为TODO。

## 具体实施方式

TODO; disclose inputs, processing, outputs, timing, units, validity, fallback, and boundaries.
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, help="Human-readable project name")
    parser.add_argument("--output", required=True, type=Path, help="Workspace directory")
    parser.add_argument("--candidate-count", type=int, default=1, help="Initial candidate count")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite known scaffold files in an existing directory without deleting other files",
    )
    return parser.parse_args()


def write_text(path: Path, content: str, force: bool) -> None:
    if path.exists() and not force:
        raise FileExistsError(f"Refusing to overwrite {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def write_csv(path: Path, headers: list[str], rows: list[list[str]], force: bool) -> None:
    if path.exists() and not force:
        raise FileExistsError(f"Refusing to overwrite {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(headers)
        writer.writerows(rows)


def main() -> int:
    args = parse_args()
    if args.candidate_count < 1 or args.candidate_count > 50:
        raise SystemExit("--candidate-count must be between 1 and 50")

    output = args.output.resolve()
    if output.exists() and any(output.iterdir()) and not args.force:
        raise SystemExit(f"Refusing non-empty output directory: {output}. Use --force explicitly.")
    output.mkdir(parents=True, exist_ok=True)

    candidates = []
    for number in range(1, args.candidate_count + 1):
        candidate_id = f"P{number}"
        candidates.append(
            {
                "id": candidate_id,
                "working_title": f"{candidate_id} CANDIDATE_TITLE",
                "technical_problem": "TODO",
                "indispensable_mechanism": "TODO",
                "technical_effect": "TODO",
                "independent_claim_evidence_ids": [],
                "overlap_with": [],
                "prior_art_risk": "unknown",
                "disclosure_risk": "unknown",
                "filing_priority": number,
                "status": "draft",
            }
        )

        candidate = output / "candidates" / candidate_id
        write_text(
            candidate / "claims.md",
            f"# {candidate_id} Claims\n\n> TODO: draft numbered claims only after evidence review.\n",
            args.force,
        )
        write_text(candidate / "description.md", DESCRIPTION_TEMPLATE.format(candidate_id=candidate_id), args.force)
        write_text(
            candidate / "abstract.md",
            f"# {candidate_id} Abstract\n\nTODO: current official character limit must be checked before filing.\n",
            args.force,
        )
        write_text(
            candidate / "figures" / "figure-plan.md",
            "# Figure Plan\n\n- 图1：TODO; provide editable source and rendered preview.\n",
            args.force,
        )
        write_text(candidate / "equations" / "equations.json", "{\n  \"equations\": []\n}\n", args.force)
        write_csv(
            candidate / "claim-evidence.csv",
            ["claim_id", "limitation", "evidence_ids", "description_paragraph", "figure_ids", "boundary"],
            [],
            args.force,
        )

    spec = {
        "schema_version": "1.0",
        "project": {
            "name": args.project,
            "jurisdiction": "CN",
            "filing_target": "invention_patent",
            "workspace_created": date.today().isoformat(),
            "public_disclosure_cutoff": "YYYY-MM-DD",
            "owner_review_status": "unconfirmed",
        },
        "portfolio": {"strategy": "split_by_independent_technical_effect", "candidates": candidates},
        "quality_gates": {
            "require_real_evidence_for_independent_claims": True,
            "allow_planned_evidence_in_claims": False,
            "require_native_word_equations": True,
            "require_editable_figures": True,
            "require_secret_scan": True,
            "require_current_official_rule_check": True,
        },
    }
    spec_path = output / "portfolio-spec.json"
    if spec_path.exists() and not args.force:
        raise FileExistsError(f"Refusing to overwrite {spec_path}")
    spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    write_csv(
        output / "evidence" / "evidence-manifest.csv",
        ["evidence_id", "type", "status", "source_path", "sha256", "claim_ids", "description"],
        [],
        args.force,
    )
    write_csv(
        output / "disclosure-timeline.csv",
        ["date", "channel", "public", "description", "evidence_path", "review_status"],
        [],
        args.force,
    )
    write_csv(
        output / "prior-art-search.csv",
        ["search_date", "database", "query", "publication_number", "priority_date", "relevant_passage", "difference", "source_url"],
        [],
        args.force,
    )
    (output / "reports").mkdir(parents=True, exist_ok=True)
    write_text(
        output / "README.md",
        "# Patent Portfolio Workspace\n\n"
        "This workspace starts incomplete by design. Fill evidence first, then claims. "
        "Generated DOCX/PDF files are review artifacts; use the current official filing tool for submission XML.\n",
        args.force,
    )

    print(json.dumps({"workspace": str(output), "candidate_count": len(candidates)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
