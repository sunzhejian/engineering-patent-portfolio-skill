<div align="center">

<img src=".github/readme-art/cover.svg" alt="" width="960">

# Engineering Patent Portfolio Skill

[![Validate](https://github.com/sunzhejian/engineering-patent-portfolio-skill/actions/workflows/validate.yml/badge.svg)](https://github.com/sunzhejian/engineering-patent-portfolio-skill/actions/workflows/validate.yml)

</div>

> <em>中文说明在前，English follows.</em>

把真实工程项目拆成多件<strong>边界清楚的专利候选</strong>，并用源码、测试、日志、图纸、数据、仿真与现场照片建立<strong>逐项证据链</strong>。Skill 同时提供原生 Word 公式、可编辑专利附图、权利要求映射、泄密扫描和交付验收。

> **这不是“自动保证授权”的工具，也不是法律意见。** 它的目标是让技术事实更真实、申请结构更清楚、审阅过程更可追溯。

<div align="center">

![专利组合工作流](showcase/workflow.svg)

</div>

## <img src=".github/readme-art/layers.svg" alt="" width="30" height="23" align="absmiddle">核心能力

- **组合拆分**：按独立技术问题、必要机制和技术效果拆分候选，避免把整个系统塞进一件申请。
- **真实性分级**：强制区分 `implemented`、`tested`、`simulation`、`planned`、`unknown`。
- **证据约束**：独立权利要求必须有已实现或已测试证据；规划项和未知项不能支撑权利要求。
- **原生公式**：MathML 转 Word OMML，公式可编辑，不再出现原始下划线表达式或公式截图。
- **规范附图**：优先黑白线稿、正交连线、统一标号、可编辑 SVG/Draw.io 源文件。
- **交付验收**：检查权利要求引用、摘要长度、说明书章节、证据映射、公式对象、附图源文件、敏感信息和 SHA-256。
- **提交边界**：DOCX/PDF 仅作为审阅稿；未经当前官方工具和模式校验，不把内部 XML 称为可提交 XML。

<div align="center">

![验收能力概览](showcase/validation-summary.svg)

</div>

## <img src=".github/readme-art/grid.svg" alt="" width="30" height="23" align="absmiddle">适用场景

- 一个大型工程项目可以拆分为多件发明或实用新型候选；
- 需要参考既有申请文件的层级与排版，但不能复制其技术表达；
- 需要把真实代码、测试、设备照片、仿真和图纸映射到权利要求；
- Word 中公式显示为原始文本，需要改成可编辑公式；
- 流程图交叉、拥挤或依赖颜色，需要重做为专利线稿；
- 需要在交给代理师或学校审核前完成一次工程真实性审计。

## <img src=".github/readme-art/bolt.svg" alt="" width="30" height="23" align="absmiddle">快速开始

```bash
git clone https://github.com/sunzhejian/engineering-patent-portfolio-skill.git
cd engineering-patent-portfolio-skill
python -m pip install -r requirements.txt
python scripts/quick_validate.py
```

完整的原生 OMML 验收需要 Microsoft Office 的 `MML2OMML.XSL`。没有 Office 的环境可先运行非 Office 检查：

```bash
python scripts/quick_validate.py --skip-omml
```

> `--skip-omml` 不代表原生公式已通过，只用于语法、证据、映射和附图结构检查。

## <img src=".github/readme-art/download.svg" alt="" width="30" height="23" align="absmiddle">安装为 Codex Skill

### Windows PowerShell

```powershell
New-Item -ItemType Junction `
  -Path "$HOME\.codex\skills\engineering-patent-portfolio" `
  -Target "$PWD\skill\engineering-patent-portfolio"
```

### macOS / Linux

```bash
ln -s "$PWD/skill/engineering-patent-portfolio" \
  "$HOME/.codex/skills/engineering-patent-portfolio"
```

<strong>然后在任务中调用：</strong>

```text
Use $engineering-patent-portfolio to split this engineering project into evidence-backed patent candidates.
```

## <img src=".github/readme-art/tools.svg" alt="" width="30" height="23" align="absmiddle">其他 Agent 工具

Skill 的核心规范是普通 Markdown 和 Python，可用于其他编码 Agent：

- Claude Code：把 Skill 目录接入当前版本支持的项目 Skill/指令目录；
- Cursor：将 `SKILL.md` 工作流转换为项目 Rule，并保留 `scripts/` 与 `references/`；
- Windsurf / Trae：作为项目规则或知识文件引用 `SKILL.md`；
- VS Code Agent：在工作区指令中引用本目录，并明确允许执行验证脚本。

不同工具的加载目录会变化，请以对应工具当前官方文档为准。不要只复制一段提示词而丢失证据模板和验证脚本。

## <img src=".github/readme-art/folder.svg" alt="" width="30" height="23" align="absmiddle">创建工作区

```bash
python skill/engineering-patent-portfolio/scripts/init_portfolio.py \
  --project "Your Engineering Project" \
  --output patent-workspace \
  --candidate-count 3
```

先填写 `evidence/evidence-manifest.csv`，再写权利要求。生成证据哈希：

```bash
python skill/engineering-patent-portfolio/scripts/validate_evidence_manifest.py \
  patent-workspace/evidence/evidence-manifest.csv \
  --project-root patent-workspace \
  --write-hashes \
  --report patent-workspace/reports/evidence-validation.json
```

<strong>渲染原生 Word 公式：</strong>

```bash
python skill/engineering-patent-portfolio/scripts/render_omml_equations.py \
  patent-workspace/candidates/P1/equations/equations.json \
  patent-workspace/candidates/P1/equations/equations.docx \
  --report patent-workspace/reports/equation-validation.json
```

<strong>最终验收：</strong>

```bash
python skill/engineering-patent-portfolio/scripts/validate_portfolio.py \
  patent-workspace \
  --report patent-workspace/reports/validation.json
```

## <img src=".github/readme-art/flask.svg" alt="" width="30" height="23" align="absmiddle">匿名可运行示例

[`examples/demo-project`](examples/demo-project) 是一个与任何真实项目无关的最小示例，包含：

- 2 条演示性权利要求；
- 2 个真实可运行的软件证据文件；
- 逐限制证据映射；
- 1 个带来源、符号、验证方法和适用边界的 MathML 公式；
- 1 张黑白可编辑 SVG 流程图；
- 明确的“非申请稿、非专利性意见”标签。

它用于证明工作流可运行，不用于证明任何真实项目具有新颖性或创造性。

## <img src=".github/readme-art/tree.svg" alt="" width="30" height="23" align="absmiddle">目录

```text
engineering-patent-portfolio-skill/
├─ skill/engineering-patent-portfolio/
│  ├─ SKILL.md
│  ├─ agents/openai.yaml
│  ├─ assets/
│  ├─ references/
│  └─ scripts/
├─ examples/demo-project/
├─ showcase/
└─ scripts/quick_validate.py
```

## <img src=".github/readme-art/book.svg" alt="" width="30" height="23" align="absmiddle">当前官方规则核验入口

- [国家知识产权局：专利法](https://www.cnipa.gov.cn/art/2020/11/23/art_97_155167.html)
- [国家知识产权局：申请文件与表格说明](https://www.cnipa.gov.cn/art/2020/6/5/art_1517_92472.html)
- [国家知识产权局：撰写及摘要要求](https://www.cnipa.gov.cn/art/2013/3/21/art_564_147418.html)
- [国家知识产权局：2026年电子申请 XML 要求](https://www.cnipa.gov.cn/art/2025/11/12/art_75_202551.html)
- [WIPO Patent Drafting Manual, 2nd edition](https://www.wipo.int/publications/en/details.jsp?id=4706&plang=EN)

> 法律、表格、XML 模式和审查实践可能变化。正式提交前必须再次核验当前官方要求，并由申请人、实际发明人和专业代理人员审核。

## <img src=".github/readme-art/shield.svg" alt="" width="30" height="23" align="absmiddle">隐私与安全

公开前人工检查账号、密码、API Key、会话密钥、个人邮箱、Wi-Fi 信息、内部域名、客户数据、照片元数据和本机绝对路径。自动扫描只能发现常见模式，不能替代人工审查。

## <img src=".github/readme-art/scale.svg" alt="" width="30" height="23" align="absmiddle">License

[MIT](LICENSE)

欢迎提交不含未公开发明内容和个人凭据的 Issue 或 Pull Request。安全问题请按 [SECURITY.md](SECURITY.md) 处理。

---

## <img src=".github/readme-art/globe.svg" alt="" width="30" height="23" align="absmiddle">English

Engineering Patent Portfolio is an evidence-first Agent Skill for decomposing a large technical project into coherent patent candidates and validating the drafting package against inspectable implementation evidence.

It provides truth labels, claim-to-evidence mapping, prior-art workflow guidance, editable patent figures, native Word OMML equation rendering, secret scanning, structural checks, and SHA-256 manifests. It never treats simulations as field tests, planned features as implemented claims, or review DOCX/PDF files as official filing XML.

### Quick use

1. Install dependencies with `python -m pip install -r requirements.txt`.
2. Run `python scripts/quick_validate.py` on a Windows machine with Microsoft Office for full native-equation validation.
3. Link `skill/engineering-patent-portfolio` into your Agent's supported skill or instruction directory.
4. Create a workspace with `init_portfolio.py`.
5. Fill and hash real evidence before drafting claims.
6. Run `validate_portfolio.py` before delivery.

> This project is not legal advice and does not guarantee filing acceptance, patentability, validity, or grant.
