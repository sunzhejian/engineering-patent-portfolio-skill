#!/usr/bin/env python3
"""Forward-test the public skill with its anonymous demonstration project."""

from __future__ import annotations

import argparse
import json
import py_compile
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "engineering-patent-portfolio"
SCRIPTS = SKILL / "scripts"


def run(command: list[str], cwd: Path | None = None) -> None:
    result = subprocess.run(command, cwd=cwd, text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(
            f"Command failed ({result.returncode}): {' '.join(command)}\n"
            f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
        )


def validate_skill_markdown() -> None:
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise RuntimeError("SKILL.md is missing YAML frontmatter")
    _, frontmatter, body = text.split("---", 2)
    keys = []
    for line in frontmatter.splitlines():
        if ":" in line:
            keys.append(line.split(":", 1)[0].strip())
    if keys != ["name", "description"]:
        raise RuntimeError(f"SKILL.md frontmatter must contain only name and description, found {keys}")
    if "engineering-patent-portfolio" not in frontmatter or len(body.strip()) < 500:
        raise RuntimeError("SKILL.md content is incomplete")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skip-omml",
        action="store_true",
        help="Skip the Microsoft Office XSL-dependent native equation check",
    )
    args = parser.parse_args()

    validate_skill_markdown()
    for script in sorted(SCRIPTS.glob("*.py")):
        py_compile.compile(str(script), doraise=True)
    for svg in ROOT.rglob("*.svg"):
        ET.parse(svg)
    run([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-v"])

    with tempfile.TemporaryDirectory(prefix="patent-skill-") as temp:
        workspace = Path(temp) / "demo-project"
        shutil.copytree(ROOT / "examples" / "demo-project", workspace)
        evidence = workspace / "evidence" / "evidence-manifest.csv"
        run(
            [
                sys.executable,
                str(SCRIPTS / "validate_evidence_manifest.py"),
                str(evidence),
                "--project-root",
                str(workspace),
                "--write-hashes",
                "--report",
                str(workspace / "reports" / "evidence-validation.json"),
            ]
        )
        run([sys.executable, "test_demo_controller.py"], cwd=workspace / "evidence")

        equations_json = workspace / "candidates" / "P1" / "equations" / "equations.json"
        equations_docx = workspace / "candidates" / "P1" / "equations" / "equations.docx"
        if args.skip_omml:
            equations_json.write_text('{\n  "equations": []\n}\n', encoding="utf-8")
        else:
            run(
                [
                    sys.executable,
                    str(SCRIPTS / "render_omml_equations.py"),
                    str(equations_json),
                    str(equations_docx),
                    "--report",
                    str(workspace / "reports" / "equation-validation.json"),
                ]
            )
        report = workspace / "reports" / "validation.json"
        run([sys.executable, str(SCRIPTS / "validate_portfolio.py"), str(workspace), "--report", str(report)])
        validation = json.loads(report.read_text(encoding="utf-8"))
        if not validation.get("ok"):
            raise RuntimeError("Demo portfolio validation did not pass")

    result = {
        "skill": "engineering-patent-portfolio",
        "python_scripts": len(list(SCRIPTS.glob("*.py"))),
        "svg_files": len(list(ROOT.rglob("*.svg"))),
        "guardrail_tests": 3,
        "native_omml_checked": not args.skip_omml,
        "anonymous_demo_passed": True,
        "ok": True,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
