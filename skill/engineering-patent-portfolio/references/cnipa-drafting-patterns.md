# CNIPA Drafting Patterns and Current-Rule Check

This reference is a workflow aid, not legal advice. Verify the current rules and forms before every final delivery.

## Official Sources to Recheck

- CNIPA Patent Law, including Article 26 on request, description, abstract, and claims: <https://www.cnipa.gov.cn/art/2020/11/23/art_97_155167.html>
- CNIPA patent application document/form guidance: <https://www.cnipa.gov.cn/art/2020/6/5/art_1517_92472.html>
- CNIPA writing/form requirements, including the 300-character abstract limit in the cited guidance: <https://www.cnipa.gov.cn/art/2013/3/21/art_564_147418.html>
- CNIPA electronic XML submission notice effective from 2026-01-01: <https://www.cnipa.gov.cn/art/2025/11/12/art_75_202551.html>
- WIPO Patent Drafting Manual, second edition: <https://www.wipo.int/publications/en/details.jsp?id=4706&plang=EN>

## Application Structure

Use the current official ordering and forms. A review package commonly separates:

1. request-form fields;
2. claims;
3. description;
4. abstract;
5. drawings and abstract drawing;
6. technical-disclosure/evidence appendix, which is normally an internal review artifact rather than part of the filed application.

## Description Pattern

### 技术领域

Name the engineering field and immediate technical object. Avoid business-purpose language.

### 背景技术

Explain the closest known technical approach and an objective technical defect. Do not state that no prior art exists unless a professional search supports that conclusion.

### 发明内容

State the technical problem, linked technical solution, and technical effects. Each effect must follow from claimed features and the disclosed mechanism.

### 附图说明

Give one concise sentence per figure. Maintain identical reference numerals across figures and embodiments.

### 具体实施方式

Disclose enough detail for a skilled person to implement the invention. Define inputs, outputs, sequencing, thresholds, formulas, units, data validity, fault handling, and alternative embodiments. For AI-related inventions, describe the model's technical input/output and interaction with the controlled technical process rather than relying on a model name.

## Claims Pattern

- Claim 1: linked technical sequence or apparatus relationship.
- Dependent claims: concrete refinements, boundaries, validation, fallback, timing, or physical configuration.
- System/device/storage-medium/program-product claims: include only when the description supports them.
- Keep dependency references valid and avoid importing unsupported matter.

## XML Boundary

Generate structured content that can be imported or copied into the current official conversion workflow. Do not label an internally generated XML file as submission-ready unless it is produced and validated against the current official schema and accepted by the current filing tool.
