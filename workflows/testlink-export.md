---
description: End-to-end TestLink export pipeline. Generate test cases from requirements → TestLink Excel → XML ready for import.
---

# /testlink-export - TestLink Export Pipeline

$ARGUMENTS

---

## Purpose

Pipeline hoàn chỉnh từ requirements → test cases → TestLink XML, sẵn sàng import vào TestLink.

Bao gồm 2 giai đoạn:
1. **Phase 1** — Generate test cases (skill `test-cases`)
2. **Phase 2** — Convert Excel → XML (skill `testlink-converter`)

---

## Sub-commands

```
/testlink-export                        - Full pipeline (interactive)
/testlink-export generate <req-file>    - Phase 1 only: generate test cases + Excel
/testlink-export convert <excel-file>   - Phase 2 only: convert Excel → XML
/testlink-export update <req-file>      - Update existing test cases then re-export
```

---

## Required Inputs

Trước khi bắt đầu, thu thập từ user:

| Input | Required | Default | Ask if missing? |
|-------|----------|---------|-----------------| 
| Requirements file / URL | ✅ | — | **Yes** |
| Feature name (slug) | ✅ | derived from file | Auto-detect, confirm |
| TestSuite name (XML) | ✅ | — | **Yes** |
| Sheet name (Excel) | ⚠️ | `TestCases` | Check first, ask if different |

---

## Workflow Flow

```
Requirements (BRD/PRD/URL)
         │
         ▼
┌─────────────────────┐
│  PHASE 1            │  skill: test-cases (TestLink mode)
│  Generate TCs       │
│  → MD test cases    │
│  → JSON intermediate│
│  → Excel (.xlsx)    │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  PHASE 2            │  skill: testlink-converter (Group A)
│  Excel → XML        │
│  → TestLink XML     │
└──────────┬──────────┘
           │
           ▼
     ✅ Ready to import
```

---

## Phase 1: Generate Test Cases

**Skill**: `test-cases` — TestLink mode active (always on for this workflow)

### Steps

1. **Read requirements** — file path hoặc URL được cung cấp
2. **Load custom rules** — đọc `skills/test-cases/assets/custom-rules.md` nếu tồn tại
3. **Extract scenarios** — functional, edge case, error handling, state transitions
4. **Generate test cases** — prefixed TC-F / TC-E / TC-ERR / TC-ST
5. **Write outputs** to `tests/<feature>/`:

| File | Description |
|------|-------------|
| `<feature>-test-cases.md` | Standard markdown test cases |
| `<feature>-testlink.json` | Intermediate JSON (schema cho script) |
| `<feature>-testlink.xlsx` | TestLink upload Excel |

6. **Run generation script**:

```shell
python skills/test-cases/scripts/generate_testlink_excel.py \
  tests/<feature>/<feature>-testlink.json \
  tests/<feature>/<feature>-testlink.xlsx
```

### Output Convention

```
tests/<feature>/
├── <feature>-test-cases.md     ← QA review file
├── <feature>-testlink.json     ← intermediate (do not edit manually)
└── <feature>-testlink.xlsx     ← TestLink upload template
```

---

## Phase 2: Convert Excel → XML

**Skill**: `testlink-converter` — Group A (Excel → XML)

### Steps

1. **Detect sheet name** in Excel (default: `TestCases`)

```shell
python -c "import openpyxl; wb = openpyxl.load_workbook('<file>.xlsx'); print(wb.sheetnames)"
```

2. **Run converter** with `--mode testsuite --suite-name "<SUITE_NAME>"`:

```shell
python skills/testlink-converter/scripts/converter.py \
  "tests/<feature>/<feature>-testlink.xlsx" \
  "<SheetName>" \
  --mode testsuite \
  --suite-name "<SUITE_NAME>"
```

3. **Output** saved to:

```
tests/<feature>/<feature>-testlink/<feature>-testlink_<Sheet>_<SUITE>_1.xml
```

### XML Mode Reference

| User prompt | CLI flags |
|-------------|-----------|
| "testsuite tên X", "suite là X" | `--mode testsuite --suite-name "X"` |
| "chỉ testcase", "không cần suite" | `--mode testcases` |
| Không nói gì | `--mode auto` (detect từ cột TestSuite) |

---

## Update Flow

Khi user cung cấp `--update` hoặc "cập nhật testcase":

```
Old test cases (MD)  +  Updated requirements
           │
           ▼
    Diff analysis (KEEP / UPDATE / REMOVE / NEW)
           │
           ▼
    Updated MD with Changelog section
           │
           ▼
    Re-generate JSON → Excel → XML
```

> Tham chiếu Update Workflow tại skill `test-cases` (`references/update-workflow.md`).

---

## Output Format

Sau khi hoàn thành cả 2 phases, báo cáo:

```markdown
## ✅ TestLink Export Complete

### Feature: <feature-name>
### Test Suite: <SUITE_NAME>

### Files Generated

| File | Path |
|------|------|
| 📋 Test Cases (MD) | tests/<feature>/<feature>-test-cases.md |
| 📊 TestLink Excel | tests/<feature>/<feature>-testlink.xlsx |
| 📄 TestLink XML   | tests/<feature>/<feature>-testlink/<...>.xml |

### Coverage Summary

| Category | Count |
|----------|-------|
| Functional | N |
| Edge Case | N |
| Error Handling | N |
| State Transition | N |
| **Total** | **N** |

### Import Instructions

1. Đăng nhập TestLink
2. Vào **Test Specification** → chọn project
3. Nhấn **Import** → format **TestLink XML**
4. Upload file: `<xml-file-path>`
5. Tất cả test cases sẽ được import vào suite **<SUITE_NAME>**
```

---

## Error Handling

| Error | Action |
|-------|--------|
| Requirements file không tìm thấy | Hỏi lại đường dẫn |
| `openpyxl` chưa cài | `pip install openpyxl>=3.1.0` |
| Sheet name không tồn tại | Detect tự động + xác nhận với user |
| XML script lỗi | In stderr + gợi ý fix |
| Converter không tìm thấy | Kiểm tra path `skills/testlink-converter/scripts/converter.py` |

---

## Skill References

| Phase | Skill | Path |
|-------|-------|------|
| Phase 1 | `test-cases` | `skills/test-cases/SKILL.md` |
| Phase 2 | `testlink-converter` | `skills/testlink-converter/SKILL.md` |
| Excel script | `generate_testlink_excel.py` | `skills/test-cases/scripts/` |
| XML converter | `converter.py` | `skills/testlink-converter/scripts/` |

---

## Examples

```
/testlink-export
→ Interactive: hỏi requirements file + suite name → full pipeline

/testlink-export generate docs/SAL-8955-Requirements.md
→ Phase 1 only, tạo MD + Excel

/testlink-export convert tests/SAL-8955-testlink.xlsx --suite LEAD_SMS
→ Phase 2 only, convert Excel sang XML với suite LEAD_SMS

/testlink-export update docs/SAL-9000-requirements.md --suite FEATURE_SUITE
→ Update existing TCs + re-export XML
```
