# Update Workflow — Revise Existing Test Cases

> Activated when UPDATE_MODE = true. Replaces the Create workflow.

## U-Step 1: Detect Flags
Same as Create Step 1 — detect both `UPDATE_MODE` and `TESTLINK_MODE`.

## U-Step 2: Locate Old Test Cases
**Required.** Find the old TC file via:
1. Same session → already known
2. User provides path explicitly
3. User mentions feature name → look for `tests/<feature>-test-cases.md`
4. Cannot determine → **ASK**: "Bạn vui lòng cung cấp đường dẫn file test case cũ"

🔴 **NEVER guess.** Must ask if cannot find.

## U-Step 3: Gather Updated Requirements
Read updated PRD/BRD/UI. Focus on **what changed**:
- New requirements, modified requirements, removed requirements, UI changes

## U-Step 4: Diff Analysis
Classify each existing TC:

| Symbol | Classification | Meaning |
|--------|---------------|---------|
| ✅ | KEEP | Requirement unchanged |
| ♻️ | UPDATE | Requirement modified → revise TC |
| ❌ | REMOVE | Requirement deleted → drop TC |
| 🆕 | NEW | New requirement → add TC |

Rules:
- Match TCs to requirements via `Requirement` field (REQ-ID)
- Preserve TC IDs for KEEP and UPDATE
- New TCs use next available ID (no gaps)
- UI-only change → UPDATE steps, keep expected results if still valid
- Apply any project-specific rules from `assets/custom-rules.md`

## U-Step 5: Generate Updated File
Same structure as Create Step 6, plus:
- **Version info** in Overview: `Version: v2 (updated from v1)`, `Update Reason: ...`
- **Changelog section** after Overview with 4 tables: Added, Updated, Removed, Unchanged
- Body includes KEEP + UPDATE + NEW. Removed only in Changelog.

## U-Step 6: Output
Write to `tests/<name>-test-cases.md` (overwrites old).
Ask user about preserving old version as `*-v1.md`.

## U-Step 6b: Regenerate TestLink Excel (if TESTLINK_MODE)
Same as Create Step 6b — JSON → script → Excel. Full updated set (excludes REMOVE).

## U-Step 7: Summary
Report table with counts: 🆕 Added, ♻️ Updated, ❌ Removed, ✅ Unchanged.
List files created/updated.
