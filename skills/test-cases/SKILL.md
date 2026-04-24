---
name: test-cases
description: "Generate test cases from PRD/BRD. Supports TestLink Excel export and incremental update mode with changelog. Triggers on test case generation, QA planning, or test scenario creation requests."
license: MIT
version: 2.0.0
---

# Test Cases Generator

Generate requirement-driven test cases from PRD/BRD documents. Supports 3 modes:
- **Create** — Fresh test case generation (standard Markdown)
- **Create + TestLink** — Markdown + TestLink Excel export
- **Update** — Incremental revision with diff analysis and changelog

## Prerequisites

```shell
pip install -r scripts/requirements.txt
```

## Mode Detection (FIRST STEP — always)

Detect **two independent flags** from user prompt:

### TestLink Flag
Active when prompt contains (case-insensitive):
- Keywords: `testlink`, `cho testlink`, `for testlink`, `upload testlink`
- Flags: `--testlink`, `--2testlink`, `--generate_testlink`

### Update Flag
Active when prompt contains (case-insensitive):
- Keywords: `update testcase`, `cập nhật testcase`, `regenerate`, `sửa testcase`, `update lại`
- Flags: `--update`, `--regenerate`, `--regen`, `--sync`

### Decision Matrix

| Update | TestLink | Action |
|:------:|:--------:|--------|
| ❌ | ❌ | **CREATE** — MD only → `references/create-workflow.md` |
| ❌ | ✅ | **CREATE** — MD + Excel → `references/create-workflow.md` |
| ✅ | ❌ | **UPDATE** — Diff + MD → `references/update-workflow.md` |
| ✅ | ✅ | **UPDATE** — Diff + MD + Excel → `references/update-workflow.md` |

## Custom Rules (Project-Specific)

Before generating, check for `assets/custom-rules.md`. If it exists:
1. Read the file
2. Apply ALL rules listed during test case generation
3. Rules override defaults when conflicting

If user mentions a specific project (e.g., "dùng rules dự án MB"):
- Look for `assets/custom-rules-<project>.md`
- Fall back to `assets/custom-rules.md`

> Testers can edit `assets/custom-rules.md` directly to add project-specific conventions.
> See the template file for format and examples.

## Workflow Routing

After mode detection, read the appropriate workflow reference:

- **Create mode** → Read `references/create-workflow.md`
- **Update mode** → Read `references/update-workflow.md`
- **TestLink JSON format** → Read `references/testlink-json-schema.md`
- **Testing principles** → Read `references/testing-principles.md`
- **Testing patterns** → Read `references/testing-patterns.md`

## Quick Reference — Test Case IDs

| Prefix | Category |
|--------|----------|
| TC-F-XXX | Functional (happy path) |
| TC-E-XXX | Edge cases (boundaries) |
| TC-ERR-XXX | Error handling (failures) |
| TC-ST-XXX | State transitions (workflows) |

## Quick Reference — Output Files

| File | When |
|------|------|
| `tests/<name>-test-cases.md` | Always |
| `tests/<name>-testlink.json` | TestLink mode |
| `tests/<name>-testlink.xlsx` | TestLink mode |

## Skill Structure

```
test-case-generator-skills/
├── SKILL.md
├── assets/
│   └── custom-rules.md          # ← Tester editable!
├── scripts/
│   ├── generate_testlink_excel.py
│   └── requirements.txt
└── references/
    ├── create-workflow.md
    ├── update-workflow.md
    ├── testlink-json-schema.md
    ├── testing-principles.md
    └── testing-patterns.md
```
