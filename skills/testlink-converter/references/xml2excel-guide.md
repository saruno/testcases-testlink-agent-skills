# XML → Excel Conversion Guide

## Script: `scripts/testlinkxml2excel.py`

### Quick Reference

```shell
python testlinkxml2excel.py <input.xml> [output.xlsx]
```

If output omitted → saves as `<input_stem>.xlsx` in same directory.

### Supported XML Formats

| Root element | Behavior |
|-------------|----------|
| `<testsuite name="...">` | Fills TestSuite column (first TC row of each suite only) |
| `<testcases>` | TestSuite column left blank |
| Nested `<testsuite>` | Flattened with `>` separator (e.g., "Parent > Child") |

### Output Excel Format

Matches `TestLinkUploadTemplate_v2.xlsx`:

| Column | Description |
|--------|-------------|
| TestSuite | Suite name (first row only per group) |
| ExternalID | TestLink external ID |
| Name | Test case name |
| Summary | Description |
| Importance | High / Medium / Low |
| PreCondition | Preconditions |
| Action | Step action |
| ExpectedResults | Expected results |

### Multi-step TCs

- First step row → all fields populated
- Subsequent steps → only Action + ExpectedResults

### Required Info from User

1. **XML file path** — bắt buộc
2. **Output path** — optional, hỏi nếu user muốn chỉ định

### Post-conversion Guidance

> "File Excel theo format TestLinkUploadTemplate_v2. Có thể chỉnh sửa rồi convert ngược lại XML."
