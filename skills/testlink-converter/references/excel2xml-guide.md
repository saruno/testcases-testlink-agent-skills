# Excel → XML Conversion Guide

## Script: `scripts/converter.py`

### Quick Reference

```shell
# Auto mode — detect from TestSuite column
python converter.py <file>.xlsx <sheet>

# Force testcases root (ignore TestSuite column)
python converter.py <file>.xlsx <sheet> --mode testcases

# Force testsuite with custom name
python converter.py <file>.xlsx <sheet> --mode testsuite --suite-name "Name"
```

### XML Mode Detection from User Prompt

| Prompt contains | Mode | CLI flag |
|----------------|------|----------|
| "chỉ testcase", "testcases only", "không cần testsuite" | `testcases` | `--mode testcases` |
| "tên testsuite là X", "đặt tên suite X", "testsuite tên X" | `testsuite` forced | `--mode testsuite --suite-name "X"` |
| Nothing special (default) | `auto` | _(no flag)_ |

### Mode Behavior

- **auto**: Cột TestSuite có giá trị → group theo suite (1 file/suite). Không có → 1 file `<testcases>`.
- **testcases**: Luôn `<testcases>` root. Bỏ qua cột TestSuite.
- **testsuite + --suite-name**: Luôn `<testsuite name="X">`. Gom tất cả TC vào 1 suite.
- **testsuite** (no name): Dùng cột TestSuite nếu có, fallback tên sheet.

### Output

- Files saved to: `<excel_dir>/<excel_stem>/`
- Naming: `<stem>_<sheet>_<suite>_N.xml`

### Required Info from User

1. **File path** — đường dẫn file Excel (bắt buộc)
2. **Sheet name** — tên sheet (bắt buộc, hỏi nếu thiếu)
3. **Suite name** — chỉ khi mode=testsuite (hỏi nếu thiếu)

### Post-conversion Guidance

> "File XML đã tạo tại `<path>`. Import vào TestLink: Test Specification → Import → TestLink XML."
