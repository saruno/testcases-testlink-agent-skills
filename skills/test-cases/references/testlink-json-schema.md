# TestLink JSON Schema

When TESTLINK_MODE is active, produce JSON for script `generate_testlink_excel.py`.

## Schema

```json
{
  "feature": "<Feature Name>",
  "test_suites": [
    {
      "name": "Functional Tests",
      "test_cases": [
        {
          "name": "[TC title — NO ID prefix]",
          "summary": "One-line description",
          "importance": "High",
          "precondition": "Text or empty string",
          "steps": [
            { "action": "Step 1 action", "expected": "Expected result" },
            { "action": "Step 2 action", "expected": "Expected result" }
          ]
        }
      ]
    }
  ]
}
```

## Rules

- `name` — concise title, NO TC-F-001 prefix (TestLink manages IDs)
- `importance` — exactly `"High"` / `"Medium"` / `"Low"`
- `precondition` — plain string, `""` if none
- `steps` — array of `{ "action", "expected" }`

## Suite Name Mapping

| Category | Suite name |
|----------|-----------|
| Functional | `"Functional Tests"` |
| Edge Case | `"Edge Case Tests"` |
| Error Handling | `"Error Handling Tests"` |
| State Transition | `"State Transition Tests"` |

## Execution

```shell
python scripts/generate_testlink_excel.py tests/<name>-testlink.json tests/<name>-testlink.xlsx
```

Output: Excel in TestLinkUploadTemplate_v2 format.
- TestSuite column filled only on first TC row per suite
- Step continuation rows: only Action + ExpectedResults
