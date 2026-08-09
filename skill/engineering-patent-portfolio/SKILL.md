---
name: engineering-patent-portfolio
description: Build and validate an evidence-backed engineering patent portfolio from source code, tests, logs, drawings, simulations, datasets, and field photos. Use when splitting a large technical project into multiple patent candidates, drafting Chinese invention-patent materials, mapping claims to real evidence, rendering native Word equations, preparing editable patent figures, checking disclosure risk, or producing review-ready DOCX/PDF and CNIPA XML-ready structured source without fabricating implementation or test results.
---

# Engineering Patent Portfolio

## Purpose

Turn a real engineering project into a defensible patent portfolio. Preserve the boundary between implemented facts, test evidence, simulations, plans, and unknowns. Generate review artifacts, not legal conclusions or filing-ready XML.

## Non-Negotiable Rules

1. Never invent devices, experiments, measurements, dates, inventors, ownership, accuracy, savings, or field results.
2. Label every technical assertion as `implemented`, `tested`, `simulation`, `planned`, or `unknown`.
3. Support every independent-claim feature with at least one real evidence item. Do not use `planned` or `unknown` items as claim support.
4. Do not expose credentials, private keys, personal accounts, internal URLs, unpublished customer data, or machine-specific paths.
5. Keep review DOCX/PDF separate from official electronic submission. Treat generated XML-like content only as structured source until validated by the current CNIPA toolchain.
6. Verify current filing rules and forms from official sources before final delivery. Patent rules change.
7. Require inventor, applicant/owner, publication timeline, and professional patent review before filing.

## Workflow

### 1. Create the Workspace

Run:

```bash
python scripts/init_portfolio.py --project "Project Name" --output patent-workspace --candidate-count 3
```

Do not overwrite a non-empty directory unless the user explicitly requests it and `--force` is supplied.

### 2. Freeze the Disclosure Timeline

Record public websites, papers, videos, competitions, sales, demonstrations, source releases, and dates. Flag any disclosure that may predate filing. Do not assume a disclosure qualifies for a grace period.

### 3. Inventory Real Evidence

Populate `evidence/evidence-manifest.csv`. Use project-relative paths and SHA-256 hashes. Read [evidence-and-claim-policy.md](references/evidence-and-claim-policy.md) before drafting.

Validate and optionally fill missing hashes:

```bash
python scripts/validate_evidence_manifest.py patent-workspace/evidence/evidence-manifest.csv --project-root . --write-hashes --report patent-workspace/reports/evidence-validation.json
```

Inspect source code, tests, logs, drawings, data schemas, simulation inputs/outputs, and field photos directly. A dashboard screenshot is not proof that its displayed value is measured or that the underlying control was executed.

### 4. Split the Portfolio

Split by independent technical problem, mechanism, and technical effect. Keep each candidate independently understandable and avoid claim duplication. Read [portfolio-splitting-guide.md](references/portfolio-splitting-guide.md).

Build a matrix with candidate ID/title, technical problem, indispensable mechanism, measurable technical effect, evidence IDs, overlap, prior-art risk, disclosure risk, and filing priority.

Prefer one coherent inventive concept per application. Place optional AI, supplier names, and implementation brands in dependent claims or embodiments only when technically necessary and evidence-backed.

### 5. Search Prior Art

Search patent databases and primary technical sources using problem terms, mechanism terms, input/output relationships, timing or state relationships, IPC/CPC classes, and Chinese/English synonyms.

Record query, date, database, publication number, priority date, relevant passages, and differences. Do not call a candidate novel or inventive solely because keyword searches found no exact title.

### 6. Draft Claims First

Draft the method or apparatus independent claim as a linked technical sequence. Every claimed relationship must appear in the description and evidence map.

Add dependent claims for thresholds, boundary conditions, fallback and fault handling, timing or confirmation rules, sensor validity, solver refinements, and supported system/device/storage-medium/program-product forms.

Avoid result-only and marketing language. Do not claim a mechanical position feedback loop when the evidence only shows a PWM-applied acknowledgement.

### 7. Write the Description

Follow this order unless current official requirements differ:

1. 权利要求书
2. 说明书：技术领域、背景技术、发明内容、附图说明、具体实施方式
3. 说明书摘要
4. 摘要附图

Define every symbol and term consistently. State input, processing, output, technical interaction, applicable boundary, and verification method. Keep simulations explicitly labeled as simulations. Read [cnipa-drafting-patterns.md](references/cnipa-drafting-patterns.md).

### 8. Build Figures and Equations

Use editable black-and-white line drawings for patent figures. Keep evidence photos in a separate technical-disclosure appendix unless a reviewer decides otherwise. Read [formula-and-figure-standard.md](references/formula-and-figure-standard.md).

For native Word equations, prepare MathML records and run:

```bash
python scripts/render_omml_equations.py equations.json equations.docx --report reports/equation-validation.json
```

The script requires `python-docx`, `lxml`, and Microsoft's `MML2OMML.XSL` or an explicit `--xsl` path. It fails rather than silently converting equations to plain text or images.

### 9. Map Claims to Evidence

For every claim, map the claim limitation, description paragraph, figure number, evidence ID, evidence status, and known boundary or unresolved gap.

Treat a missing map as a drafting defect. Treat unsupported independent-claim matter as a blocking defect.

### 10. Validate the Portfolio

Run:

```bash
python scripts/validate_portfolio.py patent-workspace --report patent-workspace/reports/validation.json
```

Resolve all errors before delivery. Review warnings manually. The validator checks required structure, evidence status, claim mapping, abstract length, claim dependencies, native OMML objects, basic secret patterns, file integrity, and available PDF metadata.

### 11. Deliver

Deliver, per candidate: request-form field table, claims, description, abstract and abstract figure, editable figures and previews, technical disclosure and evidence appendix, prior-art comparison, claim-to-evidence map, validation report, SHA-256 manifest, and XML-ready structured source with a prominent non-filing disclaimer.

State what is verified, simulated, planned, missing, and awaiting legal review.

## Quality Gates

Block completion when any of these occur:

- an independent claim relies on planned or unknown evidence;
- a quantitative result has no traceable dataset, log, or reproducible computation;
- a simulation is described as a field test;
- a formula lacks symbol definitions, source/rationale, validation method, or boundary;
- a figure contains crossed connectors, ambiguous direction, unreadable labels, or color-dependent meaning;
- a secret or credential appears in output;
- a DOCX equation is raw ASCII/LaTeX-like text instead of native OMML when native equations are required;
- official submission XML is claimed without current schema/tool validation.

## Resources

- [evidence-and-claim-policy.md](references/evidence-and-claim-policy.md): truth labels and evidence rules.
- [portfolio-splitting-guide.md](references/portfolio-splitting-guide.md): candidate decomposition and overlap control.
- [cnipa-drafting-patterns.md](references/cnipa-drafting-patterns.md): Chinese drafting order and official-source checklist.
- [formula-and-figure-standard.md](references/formula-and-figure-standard.md): native formulas and editable figures.
- `assets/portfolio-spec.example.json`: neutral portfolio schema.
- `assets/evidence-manifest.example.csv`: neutral evidence schema.
