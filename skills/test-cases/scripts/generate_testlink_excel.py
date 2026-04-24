#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
generate_testlink_excel.py
==========================
Generate a TestLink-ready Excel file (.xlsx) from a structured JSON input.
Called by the AI test-case-generator skill when TestLink mode is active.

JSON Input Format (file or stdin):
{
  "feature": "Feature Name",
  "test_suites": [
    {
      "name": "Functional Tests",
      "test_cases": [
        {
          "name": "[TC Name] Short descriptive title",
          "summary": "What this test case verifies",
          "importance": "High",        // High | Medium | Low
          "precondition": "...",        // optional
          "steps": [
            { "action": "...", "expected": "..." },
            { "action": "...", "expected": "..." }
          ]
        }
      ]
    }
  ]
}

Output Excel columns (TestLinkUploadTemplate_v2 format):
  TestSuite | ExternalID | Name | Summary | Importance | PreCondition | Action | ExpectedResults

TestSuite: filled ONLY on the first test case row of each new suite.
Extra step rows: only Action + ExpectedResults, all other columns blank.

Usage:
  python generate_testlink_excel.py <input.json> [output.xlsx]
  python generate_testlink_excel.py --stdin [output.xlsx]   (pipe JSON from stdin)

  If output.xlsx is omitted, saves as <input_stem>-testlink.xlsx
"""

import json
import os
import sys

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

COLUMNS = [
    "TestSuite",
    "ExternalID",
    "Name",
    "Summary",
    "Importance",
    "PreCondition",
    "Action",
    "ExpectedResults",
]

IMPORTANCE_VALID = {"high", "medium", "low"}

COL_WIDTHS = {
    "TestSuite":       28,
    "ExternalID":      12,
    "Name":            45,
    "Summary":         45,
    "Importance":      12,
    "PreCondition":    30,
    "Action":          50,
    "ExpectedResults": 50,
}

# Styles
_THIN        = Side(border_style="thin", color="BBBBBB")
BORDER       = Border(left=_THIN, right=_THIN, top=_THIN, bottom=_THIN)
HEADER_FILL  = PatternFill("solid", fgColor="1F4E79")
HEADER_FONT  = Font(bold=True, color="FFFFFF", name="Calibri", size=11)
SUITE_FILL   = PatternFill("solid", fgColor="DEEAF1")
SUITE_FONT   = Font(bold=True, name="Calibri", size=10)
DATA_FONT    = Font(name="Calibri", size=10)
STEP_FILL    = PatternFill("solid", fgColor="F7F7F7")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _normalize_importance(value: str) -> str:
    """Ensure importance is High / Medium / Low (case-insensitive input)."""
    normalized = str(value).strip().lower()
    mapping = {"high": "High", "medium": "Medium", "low": "Low",
                "3": "High", "2": "Medium", "1": "Low",
                "cao": "High", "tb": "Medium", "thấp": "Low"}
    return mapping.get(normalized, "Medium")


def _flatten_to_rows(data: dict) -> list[dict]:
    """
    Convert JSON structure to flat list of row dicts for Excel.
    TestSuite column written only on first TC of each suite.
    """
    rows = []
    last_suite = None

    for suite in data.get("test_suites", []):
        suite_name = suite.get("name", "").strip()

        for tc in suite.get("test_cases", []):
            tc_name     = tc.get("name", "").strip()
            summary     = tc.get("summary", "").strip()
            importance  = _normalize_importance(tc.get("importance", "Medium"))
            precondition = tc.get("precondition", "").strip()
            steps       = tc.get("steps", [])

            # Only emit suite name on first TC of each new suite
            suite_col = suite_name if suite_name != last_suite else ""
            last_suite = suite_name

            if not steps:
                rows.append({
                    "TestSuite":       suite_col,
                    "ExternalID":      "",
                    "Name":            tc_name,
                    "Summary":         summary,
                    "Importance":      importance,
                    "PreCondition":    precondition,
                    "Action":          "",
                    "ExpectedResults": "",
                })
                continue

            for i, step in enumerate(steps):
                action   = step.get("action", "").strip()
                expected = step.get("expected", "").strip()

                if i == 0:
                    rows.append({
                        "TestSuite":       suite_col,
                        "ExternalID":      "",
                        "Name":            tc_name,
                        "Summary":         summary,
                        "Importance":      importance,
                        "PreCondition":    precondition,
                        "Action":          action,
                        "ExpectedResults": expected,
                    })
                else:
                    rows.append({
                        "TestSuite":       "",
                        "ExternalID":      "",
                        "Name":            "",
                        "Summary":         "",
                        "Importance":      "",
                        "PreCondition":    "",
                        "Action":          action,
                        "ExpectedResults": expected,
                    })

    return rows


def _write_excel(rows: list[dict], output_path: str, sheet_name: str = "TestCases") -> None:
    """Write flattened rows to .xlsx with styled headers."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_name

    # Header row
    for col_idx, col_name in enumerate(COLUMNS, 1):
        cell = ws.cell(row=1, column=col_idx, value=col_name)
        cell.font      = HEADER_FONT
        cell.fill      = HEADER_FILL
        cell.border    = BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 28
    ws.freeze_panes = "A2"

    # Data rows
    for row_idx, row_data in enumerate(rows, 2):
        is_suite_first = bool(row_data.get("TestSuite"))
        is_step_only   = not row_data.get("Name") and bool(row_data.get("Action"))

        for col_idx, col_name in enumerate(COLUMNS, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=row_data.get(col_name, "") or "")
            cell.border    = BORDER
            cell.alignment = Alignment(vertical="center", wrap_text=True)

            if is_suite_first:
                cell.fill = SUITE_FILL
                cell.font = SUITE_FONT
            elif is_step_only:
                cell.fill = STEP_FILL
                cell.font = DATA_FONT
            else:
                cell.font = DATA_FONT

    # Column widths
    for col_idx, col_name in enumerate(COLUMNS, 1):
        ws.column_dimensions[get_column_letter(col_idx)].width = COL_WIDTHS.get(col_name, 20)

    wb.save(output_path)
    print(f"TestLink Excel saved: {output_path}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    args = [a for a in sys.argv[1:] if a != "--stdin"]
    use_stdin = "--stdin" in sys.argv[1:]

    if use_stdin:
        raw = sys.stdin.read()
        data = json.loads(raw)
        output_path = args[0] if args else "testlink_output.xlsx"
    elif len(args) >= 1:
        json_path = args[0]
        if not os.path.isfile(json_path):
            print(f"Error: File not found — {json_path}")
            sys.exit(1)
        with open(json_path, encoding="utf-8-sig") as f:
            data = json.load(f)
        if len(args) >= 2:
            output_path = args[1]
        else:
            stem = os.path.splitext(os.path.abspath(json_path))[0]
            output_path = f"{stem}-testlink.xlsx"
    else:
        print(__doc__)
        sys.exit(1)

    rows = _flatten_to_rows(data)
    if not rows:
        print("Warning: No test cases found in input JSON.")
        sys.exit(1)

    print(f"Generating {len(rows)} rows from {len(data.get('test_suites', []))} test suite(s)...")
    _write_excel(rows, output_path)


if __name__ == "__main__":
    main()
