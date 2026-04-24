---
name: testlink-converter
description: "Convert test cases between Excel, XML, and Markdown for TestLink. Use when testers need to import/export test cases, convert formats, or prepare data for TestLink upload."
license: MIT
version: 1.0.0
---

# TestLink Converter

Convert test cases between Excel ↔ XML ↔ Markdown for TestLink import/export.

## Prerequisites

Install dependencies before first use:

```shell
pip install -r scripts/requirements.txt
```

## Request Classification

Classify user request into one of 3 groups:

| Group | Trigger keywords | Script | Reference |
|-------|-----------------|--------|-----------|
| **A** Excel→XML | "convert xml", "export xml", "excel sang xml", "import testlink" | `scripts/converter.py` | `references/excel2xml-guide.md` |
| **B** Excel→Markdown | "convert markdown", "export md", "excel sang md" | `scripts/converter.py -m` | `references/excel2md-guide.md` |
| **C** XML→Excel | "xml sang excel", "convert to excel", "chuyển sang excel" | `scripts/testlinkxml2excel.py` | `references/xml2excel-guide.md` |

Read the corresponding reference guide for detailed instructions.

## Group A: Excel → XML

1. Detect XML mode from prompt. Read `references/excel2xml-guide.md` for mode detection table.
2. Gather file path + sheet name. Ask user if missing.
3. Execute:

```shell
# Auto (default)
python scripts/converter.py <file>.xlsx <sheet>

# Force testcases only
python scripts/converter.py <file>.xlsx <sheet> --mode testcases

# Force testsuite with name
python scripts/converter.py <file>.xlsx <sheet> --mode testsuite --suite-name "Name"
```

4. Report output path + import instructions.

## Group B: Excel → Markdown

1. Detect split preference from prompt. Read `references/excel2md-guide.md`.
2. Gather file path + sheet name. Ask user if missing.
3. Execute:

```shell
python scripts/converter.py -m <file>.xlsx <sheet> --split
python scripts/converter.py -m <file>.xlsx <sheet> --no-split
```

4. Report output directory + file count.

## Group C: XML → Excel

1. Gather XML file path from user. Read `references/xml2excel-guide.md`.
2. Execute:

```shell
python scripts/testlinkxml2excel.py <input.xml> [output.xlsx]
```

3. Report output path. Mention template compatibility.

## Excel Template

Template mẫu tại `assets/TestLinkUploadTemplate_v2.xlsx`.
Column schema documented in `references/excel-template.md`.

Copy template to user's working directory when they need a blank template.

## Workflow Overview

```
Excel (.xlsx) ──converter.py──→ XML (.xml) ──→ Import TestLink
     │                              │
     │                    testlinkxml2excel.py
     │                              │
     ├──converter.py -m──→ Markdown (.md) ──→ Review
     │
     └── Template: assets/TestLinkUploadTemplate_v2.xlsx
```

## Important Notes

- Always ask for missing info (file path, sheet name, suite name) before executing.
- After conversion, provide clear next-step guidance for the tester.
- For template reference, see `references/excel-template.md`.
