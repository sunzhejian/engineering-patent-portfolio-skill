from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skill" / "engineering-patent-portfolio" / "scripts"
DEMO = ROOT / "examples" / "demo-project"


def execute(*arguments: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, *arguments], cwd=cwd, text=True, capture_output=True)


class GuardrailTests(unittest.TestCase):
    def test_initializer_refuses_non_empty_output(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "occupied"
            output.mkdir()
            (output / "keep.txt").write_text("keep", encoding="utf-8")
            result = execute(
                str(SCRIPTS / "init_portfolio.py"),
                "--project",
                "Demo",
                "--output",
                str(output),
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Refusing non-empty output directory", result.stderr + result.stdout)
            self.assertEqual((output / "keep.txt").read_text(encoding="utf-8"), "keep")

    def test_planned_evidence_cannot_support_claim(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest = root / "evidence-manifest.csv"
            with manifest.open("w", encoding="utf-8-sig", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(["evidence_id", "type", "status", "source_path", "sha256", "claim_ids", "description"])
                writer.writerow(["E001", "document", "planned", "", "", "1", "future feature"])
            result = execute(
                str(SCRIPTS / "validate_evidence_manifest.py"),
                str(manifest),
                "--project-root",
                str(root),
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("planned evidence cannot support claims", result.stdout)

    def test_secret_pattern_blocks_portfolio(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp) / "demo"
            shutil.copytree(DEMO, workspace)
            equations = workspace / "candidates" / "P1" / "equations" / "equations.json"
            equations.write_text(json.dumps({"equations": []}), encoding="utf-8")
            fake_secret = "sk-" + ("A" * 28)
            (workspace / "unsafe.md").write_text(f"temporary_key={fake_secret}\n", encoding="utf-8")
            result = execute(str(SCRIPTS / "validate_portfolio.py"), str(workspace))
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("OpenAI-like key", result.stdout)


if __name__ == "__main__":
    unittest.main()
