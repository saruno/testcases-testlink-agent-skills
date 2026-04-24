# Create Workflow — Generate Test Cases

## Steps

### Step 1: Detect Mode
Check prompt for TestLink/Update keywords. See `SKILL.md` mode detection.
Set flags: `TESTLINK_MODE`, `UPDATE_MODE`.

### Step 2: Gather Requirements
- Read PRD/BRD file if path provided
- Capture verbal requirements
- Load custom rules from `assets/custom-rules.md` if it exists
- Clarify: core flows, acceptance criteria, edge cases, platforms

### Step 3: Extract Scenarios
Analyze requirements → 4 categories:
1. **Functional** — Normal use cases
2. **Edge cases** — Boundaries, empty states, max limits
3. **Error** — Invalid inputs, permission, network failures
4. **State transitions** — All valid transitions (if stateful)

### Step 4: Generate Test Cases
- IDs: TC-F-XXX, TC-E-XXX, TC-ERR-XXX, TC-ST-XXX
- Clear titles, requirement traceability, priority
- Executable steps, measurable expected results
- Apply any project-specific rules from `assets/custom-rules.md`

### Step 5: Validate Coverage
- Every requirement → at least 1 TC
- Happy path, edge cases, error handling all covered
- Coverage matrix complete
- Fill gaps if found

### Step 6: Output
Write to `tests/<name>-test-cases.md`. Structure:

```markdown
# Test Cases: [Feature]
## Overview
## Test Case Categories
### 1. Functional Tests
#### TC-F-001: [Title]
- **Requirement**: REQ-ID
- **Priority**: High/Medium/Low
- **Preconditions**: ...
- **Test Steps**: 1. ... 2. ...
- **Expected Results**: ...
### 2. Edge Case Tests
### 3. Error Handling Tests
### 4. State Transition Tests (if applicable)
## Test Coverage Matrix
## Notes
```

### Step 6b: TestLink Excel (only when TESTLINK_MODE = true)
1. Write JSON to `tests/<name>-testlink.json` (see `references/testlink-json-schema.md`)
2. Run: `python scripts/generate_testlink_excel.py <json> <xlsx>`
3. Ensure `openpyxl` installed: `pip install -r scripts/requirements.txt`

### Step 7: Summary
Report: total TCs, coverage breakdown, assumptions, files created.
