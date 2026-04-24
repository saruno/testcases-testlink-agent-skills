#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
testlinkxml2excel.py
====================
Convert TestLink XML export to Excel (.xlsx) in v2 template format.

Supports two XML root formats:
  A) <testsuite name="...">   — exports with TestSuite column
  B) <testcases>              — TestSuite column left blank

Output Excel columns:
  TestSuite | ExternalID | Name | Summary | Importance | PreCondition | Action | ExpectedResults

Multi-step test cases:
  First row  → all fields
  Extra rows → only Action + ExpectedResults (same as template convention)

Usage:
  python testlinkxml2excel.py <input.xml> [output.xlsx]

  If output is omitted, saves as <input_stem>.xlsx next to the XML file.

Original concept: Gavin Wang (https://gavin-wang-note.github.io/2023/05/19/testlink_xml_excel/)
Modernized: Python 3 + openpyxl + full-step + importance support
"""

import os
import re
import sys
from lxml import etree
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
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

IMPORTANCE_LABEL = {"1": "Low", "2": "Medium", "3": "High"}

# Strip HTML tags from CDATA content
_HTML_TAG_RE = re.compile(r"<[^>]+>")


def _clean(text) -> str:
    """Strip HTML tags and normalize whitespace from CDATA text."""
    if text is None:
        return ""
    cleaned = _HTML_TAG_RE.sub("", text)
    return cleaned.strip()


def _get_text(node, xpath: str) -> str:
    """Safely extract text from an xpath child node."""
    el = node.find(xpath)
    return _clean(el.text) if el is not None else ""


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

class TestLinkXMLParser:
    """
    Parse TestLink XML into a flat list of row dicts matching COLUMNS.

    Handles:
      - <testsuite> as root  → fills TestSuite column
      - <testcases>  as root → TestSuite column is blank
      - Multiple steps per testcase → extra rows with only Action/ExpectedResults
      - Recursive nested testsuites (sub-suites)
    """

    def __init__(self, xml_path: str):
        tree = etree.parse(xml_path)
        self.root = tree.getroot()
        self.rows: list[dict] = []

    def parse(self) -> list[dict]:
        self.rows = []
        self._last_suite_written = None   # track to emit suite only on first TC
        if self.root.tag == "testsuite":
            self._process_testsuite(self.root)
        elif self.root.tag == "testcases":
            for child in self.root:
                if child.tag == "testcase":
                    self._process_testcase(child, suite_name="")
                elif child.tag == "testsuite":
                    self._process_testsuite(child)
        else:
            # Fallback: try processing root as testsuite
            self._process_testsuite(self.root)
        return self.rows

    def _process_testsuite(self, suite_node, parent_suite: str = "") -> None:
        """Recursively process a <testsuite> node."""
        suite_name = suite_node.get("name", "").strip()
        # Compose nested suite path if there are sub-suites
        full_suite = f"{parent_suite} > {suite_name}".lstrip(" > ") if parent_suite else suite_name

        for child in suite_node:
            if child.tag == "testcase":
                self._process_testcase(child, suite_name=full_suite)
            elif child.tag == "testsuite":
                self._process_testsuite(child, parent_suite=full_suite)
            # skip node_order, details, etc.

    def _process_testcase(self, tc_node, suite_name: str) -> None:
        """
        Convert a <testcase> node into one or more Excel rows.

        TestSuite is written ONLY on the first testcase row of each new suite.
        Subsequent testcases in the same suite leave TestSuite blank.
        """
        name        = tc_node.get("name", "").strip()
        external_id = _get_text(tc_node, "externalid")
        summary     = _get_text(tc_node, "summary")
        precond     = _get_text(tc_node, "preconditions")
        imp_raw     = _get_text(tc_node, "importance")
        importance  = IMPORTANCE_LABEL.get(imp_raw, imp_raw)  # "3" → "High"

        # Only emit suite name once — on the first testcase row of that suite
        if suite_name and suite_name != self._last_suite_written:
            suite_col = suite_name
            self._last_suite_written = suite_name
        else:
            suite_col = ""

        steps = tc_node.findall("steps/step")

        if not steps:
            # No steps — single row
            self.rows.append({
                "TestSuite":       suite_col,
                "ExternalID":      external_id,
                "Name":            name,
                "Summary":         summary,
                "Importance":      importance,
                "PreCondition":    precond,
                "Action":          "",
                "ExpectedResults": "",
            })
            return

        for i, step in enumerate(steps):
            action   = _clean(step.findtext("actions"))
            expected = _clean(step.findtext("expectedresults"))

            if i == 0:
                # First step row → all fields (suite_col already resolved above)
                self.rows.append({
                    "TestSuite":       suite_col,
                    "ExternalID":      external_id,
                    "Name":            name,
                    "Summary":         summary,
                    "Importance":      importance,
                    "PreCondition":    precond,
                    "Action":          action,
                    "ExpectedResults": expected,
                })
            else:
                # Extra step rows → only Action + ExpectedResults
                self.rows.append({
                    "TestSuite":       "",
                    "ExternalID":      "",
                    "Name":            "",
                    "Summary":         "",
                    "Importance":      "",
                    "PreCondition":    "",
                    "Action":          action,
                    "ExpectedResults": expected,
                })


# ---------------------------------------------------------------------------
# Excel Writer
# ---------------------------------------------------------------------------

class ExcelWriter:
    """Write parsed rows to .xlsx with styled headers."""

    HEADER_FILL  = PatternFill("solid", fgColor="1F4E79")
    HEADER_FONT  = Font(bold=True, color="FFFFFF", name="Calibri", size=11)
    SUITE_FILL   = PatternFill("solid", fgColor="DEEAF1")
    TC_FILL      = PatternFill("solid", fgColor="FFFFFF")
    STEP_FILL    = PatternFill("solid", fgColor="F2F2F2")

    _THIN = Side(border_style="thin", color="BBBBBB")
    BORDER = Border(left=_THIN, right=_THIN, top=_THIN, bottom=_THIN)

    COL_WIDTHS = {
        "TestSuite":      28,
        "ExternalID":     13,
        "Name":           45,
        "Summary":        45,
        "Importance":     12,
        "PreCondition":   30,
        "Action":         50,
        "ExpectedResults": 50,
    }

    def write(self, rows: list[dict], output_path: str) -> None:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "TestCases"

        # Header row
        for col_idx, col_name in enumerate(COLUMNS, 1):
            cell = ws.cell(row=1, column=col_idx, value=col_name)
            cell.font  = self.HEADER_FONT
            cell.fill  = self.HEADER_FILL
            cell.border = self.BORDER
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        ws.row_dimensions[1].height = 28
        ws.freeze_panes = "A2"

        # Data rows
        for row_idx, row_data in enumerate(rows, 2):
            is_suite_row = bool(row_data.get("TestSuite")) and not row_data.get("Name")
            is_step_row  = not row_data.get("Name") and row_data.get("Action")

            for col_idx, col_name in enumerate(COLUMNS, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=row_data.get(col_name, ""))
                cell.border = self.BORDER
                cell.alignment = Alignment(vertical="center", wrap_text=True)

                if is_suite_row:
                    cell.fill = self.SUITE_FILL
                    cell.font = Font(bold=True, name="Calibri", size=10)
                elif is_step_row:
                    cell.fill = self.STEP_FILL
                    cell.font = Font(name="Calibri", size=10)
                else:
                    cell.font = Font(name="Calibri", size=10)

        # Column widths
        for col_idx, col_name in enumerate(COLUMNS, 1):
            ws.column_dimensions[get_column_letter(col_idx)].width = self.COL_WIDTHS.get(col_name, 20)

        wb.save(output_path)
        print(f"Excel saved: {output_path}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    if len(sys.argv) < 2:
        print("Usage: python testlinkxml2excel.py <input.xml> [output.xlsx]")
        sys.exit(1)

    xml_path = sys.argv[1]
    if not os.path.isfile(xml_path):
        print(f"Error: File not found — {xml_path}")
        sys.exit(1)

    if len(sys.argv) >= 3:
        xlsx_path = sys.argv[2]
    else:
        stem = os.path.splitext(os.path.abspath(xml_path))[0]
        xlsx_path = f"{stem}.xlsx"

    # Parse
    parser = TestLinkXMLParser(xml_path)
    rows   = parser.parse()
    print(f"Parsed {len(rows)} rows from {os.path.basename(xml_path)}")

    # Write
    writer = ExcelWriter()
    writer.write(rows, xlsx_path)


if __name__ == "__main__":
    main()
