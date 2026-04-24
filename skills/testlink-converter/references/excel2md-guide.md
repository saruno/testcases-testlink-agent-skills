# Excel → Markdown Conversion Guide

## Script: `scripts/converter.py -m`

### Quick Reference

```shell
# Split each TC into separate .md file
python converter.py -m <file>.xlsx <sheet> --split

# All TCs in single .md file
python converter.py -m <file>.xlsx <sheet> --no-split

# Interactive (asks split preference)
python converter.py -m <file>.xlsx <sheet>
```

### Split Mode Detection from User Prompt

| Prompt contains | Split | Flag |
|----------------|-------|------|
| "tách file", "split", "mỗi TC 1 file" | Yes | `--split` |
| "1 file", "gộp", "không tách" | No | `--no-split` |
| Not specified | Ask user | _(interactive)_ |

### Output

- Directory: `<excel_dir>/<excel_stem>/<sheet>/`
- Split mode: one `<TC_name>_N.md` per test case
- No-split: one `<excel_stem>_N.md` for all

### Markdown Format

```markdown
# TestSuite: [Suite Name]
## [TC Name]

**Summary:** ...
**Importance:** High/Medium/Low
**PreCondition:** ...

### Step 1
- **Action:** ...
- **Expected:** ...
```

### Required Info from User

1. **File path** — bắt buộc
2. **Sheet name** — bắt buộc, hỏi nếu thiếu
3. **Split preference** — hỏi nếu không rõ
