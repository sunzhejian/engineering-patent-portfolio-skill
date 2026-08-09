#!/usr/bin/env python3
"""Render verified MathML records as editable native Word OMML equations."""

from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


OFFICE_MATH_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON list or {'equations': [...]} file")
    parser.add_argument("output", type=Path, help="DOCX output")
    parser.add_argument("--xsl", type=Path, help="Explicit MML2OMML.XSL path")
    parser.add_argument("--report", type=Path)
    return parser.parse_args()


def dependency_error(exc: ImportError) -> SystemExit:
    return SystemExit(
        f"Missing dependency: {exc}. Install with: python -m pip install python-docx lxml"
    )


def find_xsl(explicit: Path | None) -> Path:
    candidates = []
    if explicit:
        candidates.append(explicit)
    candidates.extend(
        [
            Path(r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL"),
            Path(r"C:\Program Files (x86)\Microsoft Office\root\Office16\MML2OMML.XSL"),
        ]
    )
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    raise SystemExit(
        "MML2OMML.XSL was not found. Install Microsoft Office or pass --xsl. "
        "No plain-text or image fallback was used."
    )


def count_omml(docx_path: Path) -> int:
    with zipfile.ZipFile(docx_path) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
    return len(root.findall(f".//{{{OFFICE_MATH_NS}}}oMath"))


def main() -> int:
    args = parse_args()
    try:
        from docx import Document
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.oxml import parse_xml
        from docx.oxml.ns import qn
        from docx.shared import Pt
        from lxml import etree
    except ImportError as exc:
        raise dependency_error(exc)

    payload = json.loads(args.input.read_text(encoding="utf-8"))
    equations = payload.get("equations", []) if isinstance(payload, dict) else payload
    if not isinstance(equations, list) or not equations:
        raise SystemExit("Input must contain at least one equation record")

    required = {"id", "mathml", "symbols", "basis", "verification", "boundary", "evidence_ids"}
    errors: list[str] = []
    seen: set[str] = set()
    for index, record in enumerate(equations, start=1):
        if not isinstance(record, dict):
            errors.append(f"record {index}: must be an object")
            continue
        missing = sorted(key for key in required if not record.get(key))
        if missing:
            errors.append(f"record {index}: missing {missing}")
        equation_id = str(record.get("id", ""))
        if equation_id in seen:
            errors.append(f"record {index}: duplicate id {equation_id!r}")
        seen.add(equation_id)
    if errors:
        raise SystemExit("\n".join(errors))

    xsl_path = find_xsl(args.xsl)
    parser = etree.XMLParser(resolve_entities=False, no_network=True, recover=False)
    transform = etree.XSLT(etree.parse(str(xsl_path), parser))

    document = Document()
    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10.5)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")
    title = document.add_paragraph("Native equation review sheet / 原生公式审阅表")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.runs[0].bold = True

    for record in equations:
        raw = str(record["mathml"]).encode("utf-8")
        mathml = etree.fromstring(raw, parser)
        if etree.QName(mathml).localname != "math":
            raise SystemExit(f"{record['id']}: MathML root must be <math>")
        result = transform(mathml)
        root = result.getroot()
        if root is None or etree.QName(root).localname != "oMath":
            raise SystemExit(f"{record['id']}: conversion did not produce an OMML oMath root")

        table = document.add_table(rows=1, cols=2)
        formula_paragraph = table.cell(0, 0).paragraphs[0]
        formula_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        formula_paragraph._p.append(parse_xml(etree.tostring(root, encoding="utf-8")))
        number_paragraph = table.cell(0, 1).paragraphs[0]
        number_paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        number_paragraph.add_run(f"({record['id']})")

        metadata = document.add_paragraph()
        metadata.add_run("Symbols / 符号: ").bold = True
        symbols = record["symbols"]
        metadata.add_run(json.dumps(symbols, ensure_ascii=False) if not isinstance(symbols, str) else symbols)
        for label, key in (
            ("Basis / 依据", "basis"),
            ("Verification / 验证", "verification"),
            ("Boundary / 边界", "boundary"),
            ("Evidence / 证据", "evidence_ids"),
        ):
            paragraph = document.add_paragraph()
            paragraph.add_run(f"{label}: ").bold = True
            value = record[key]
            paragraph.add_run(json.dumps(value, ensure_ascii=False) if not isinstance(value, str) else value)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    document.save(args.output)
    native_count = count_omml(args.output)
    result = {
        "input": str(args.input.resolve()),
        "output": str(args.output.resolve()),
        "xsl": str(xsl_path),
        "equation_count": len(equations),
        "native_omml_count": native_count,
        "ok": native_count == len(equations),
    }
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
