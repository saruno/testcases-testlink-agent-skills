# TestLink Excel ↔ XML / Markdown Converter
#
# Excel Column Layout (v2):
#
# | TestSuite | ExternalID | Name | Summary | Importance | PreCondition | Action | ExpectedResults |
#
# Rules:
#   - TestSuite column: if a row has a value → starts a new test-suite group.
#     Leave blank on subsequent rows to add test cases / steps to the same suite.
#   - Name column: if a row has a value → starts a new test case.
#     Leave blank on subsequent rows to add more steps to that test case.
#   - Importance: High/3, Medium/2 (default), Low/1
#
# XML output modes:
#   auto (default):
#     A) TestSuite column has values → one XML per suite, root=<testsuite>
#     B) TestSuite column absent/blank → one XML file, root=<testcases>
#
#   testcases (forced):
#     Always output root=<testcases>, ignore TestSuite column
#
#   testsuite (forced):
#     Always output root=<testsuite name="...">, uses --suite-name or
#     falls back to TestSuite column values
#
# TestLink XML reference:
#   testsuite format:  https://github.com/TestLinkOpenSourceTRMS/testlink-code
#   import rules: root is <testsuite> when grouping; plain <testcases> when only testcases

import os
import sys
from collections import defaultdict

import pandas as pd
from xml.etree.ElementTree import Element, SubElement, tostring
from xml.dom import minidom


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

IMPORTANCE_MAP: dict[str, str] = {
    "high": "3", "cao": "3", "3": "3",
    "medium": "2", "trung bình": "2", "tb": "2", "2": "2",
    "low": "1", "thấp": "1", "1": "1",
}
DEFAULT_IMPORTANCE = "2"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _resolve_importance(value) -> str:
    if pd.isna(value):
        return DEFAULT_IMPORTANCE
    return IMPORTANCE_MAP.get(str(value).strip().lower(), DEFAULT_IMPORTANCE)


def _cdata(text: str) -> str:
    return f"<![CDATA[{text}]]>"


def _cdata_text(value) -> str:
    """Plain CDATA wrapping (no <p> tag) — matches TestLink export format."""
    if pd.isna(value):
        return _cdata("")
    return _cdata(str(value).strip())


def _next_serial_path(folder: str, stem: str) -> str:
    """Return next available path: folder/stem_1.xml, stem_2.xml, ..."""
    n = 1
    while os.path.exists(os.path.join(folder, f"{stem}_{n}.xml")):
        n += 1
    return os.path.join(folder, f"{stem}_{n}.xml")


def _pretty_xml(root: Element) -> str:
    """Serialize Element to indented XML string with UTF-8 declaration."""
    raw = tostring(root, encoding="unicode")
    dom = minidom.parseString(f'<root>{raw}</root>')
    # Rebuild from root's first child to avoid minidom double-wrapping
    dom2 = minidom.parseString(raw.encode("utf-8"))
    pretty = dom2.toprettyxml(indent="\t", encoding=None)
    # Ensure correct XML declaration (minidom may omit encoding)
    lines = pretty.splitlines()
    if lines and lines[0].startswith("<?xml"):
        lines[0] = '<?xml version="1.0" encoding="UTF-8"?>'
    else:
        lines.insert(0, '<?xml version="1.0" encoding="UTF-8"?>')
    result = "\n".join(lines)
    # Restore < > & inside CDATA that minidom double-encodes
    result = result.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
    return result


def _build_testcase_element(parent: Element, row: pd.Series,
                             has_external_id: bool, has_precondition: bool,
                             has_importance: bool, precondition_col: str) -> Element:
    """Append a <testcase> element to parent and return it (steps not added here)."""
    tc = SubElement(parent, "testcase", name=str(row["Name"]).strip())

    node_order = SubElement(tc, "node_order")
    node_order.text = _cdata("0")

    if has_external_id and pd.notnull(row.get("ExternalID")):
        ext = SubElement(tc, "externalid")
        ext.text = _cdata(str(row["ExternalID"]).strip())

    version = SubElement(tc, "version")
    version.text = _cdata("1")

    summary = SubElement(tc, "summary")
    summary.text = _cdata_text(row.get("Summary"))

    precond = SubElement(tc, "preconditions")
    if has_precondition and pd.notnull(row.get(precondition_col)):
        precond.text = _cdata_text(row[precondition_col])
    else:
        precond.text = _cdata("")

    exec_type = SubElement(tc, "execution_type")
    exec_type.text = _cdata("1")

    importance = SubElement(tc, "importance")
    importance.text = _cdata(
        _resolve_importance(row.get("Importance") if has_importance else None)
    )

    SubElement(tc, "estimated_exec_duration")

    status = SubElement(tc, "status")
    status.text = "1"
    is_open = SubElement(tc, "is_open")
    is_open.text = "1"
    active = SubElement(tc, "active")
    active.text = "1"

    return tc


def _add_step(steps_el: Element, step_number: int, action, expected) -> None:
    step = SubElement(steps_el, "step")

    sn = SubElement(step, "step_number")
    sn.text = _cdata(str(step_number))

    act = SubElement(step, "actions")
    act.text = _cdata_text(action)

    exp = SubElement(step, "expectedresults")
    exp.text = _cdata_text(expected)

    et = SubElement(step, "execution_type")
    et.text = _cdata("1")


# ---------------------------------------------------------------------------
# Converter
# ---------------------------------------------------------------------------

class Converter:
    def __init__(self) -> None:
        pass

    # -----------------------------------------------------------------------
    # Excel → XML
    # -----------------------------------------------------------------------
    def convert_to_xml(self, excel_file_path: str, sheet_name: str,
                       xml_mode: str = "auto",
                       force_suite_name: str | None = None) -> None:
        """
        Convert an Excel sheet to TestLink XML.

        Args:
            excel_file_path: Path to .xlsx file
            sheet_name:      Sheet name to read
            xml_mode:        'auto' | 'testcases' | 'testsuite'
                - auto: detect from TestSuite column (original behavior)
                - testcases: force <testcases> root, ignore TestSuite column
                - testsuite: force <testsuite> root
            force_suite_name: When xml_mode='testsuite', use this name for the
                              single root <testsuite>. If None with mode='testsuite',
                              falls back to TestSuite column values or sheet name.
        """
        try:
            df = pd.read_excel(excel_file_path, sheet_name=sheet_name)
        except Exception as e:
            print(f"Error reading Excel: {e}")
            sys.exit(1)

        # Detect optional columns
        has_testsuite   = "TestSuite" in df.columns and df["TestSuite"].notna().any()
        has_external_id = "ExternalID" in df.columns
        has_importance  = "Importance" in df.columns
        has_precondition = "Precondition" in df.columns or "PreCondition" in df.columns
        precondition_col = "PreCondition" if "PreCondition" in df.columns else "Precondition"

        # Output directory = <excel_dir>/<excel_stem>/
        excel_abs  = os.path.abspath(excel_file_path)
        excel_dir  = os.path.dirname(excel_abs)
        excel_stem = os.path.splitext(os.path.basename(excel_abs))[0]
        output_dir = os.path.join(excel_dir, excel_stem)
        os.makedirs(output_dir, exist_ok=True)

        # ---- Mode routing ----
        if xml_mode == "testcases":
            # Forced: always <testcases> root, ignore TestSuite column
            self._convert_to_xml_testcases_only(
                df, sheet_name, output_dir, excel_stem,
                has_external_id, has_importance, has_precondition, precondition_col
            )
        elif xml_mode == "testsuite":
            # Forced: always <testsuite> root
            if force_suite_name:
                # Single suite with forced name — wrap ALL rows
                self._convert_to_xml_single_testsuite(
                    df, sheet_name, output_dir, excel_stem,
                    has_external_id, has_importance, has_precondition, precondition_col,
                    suite_name=force_suite_name
                )
            elif has_testsuite:
                # Use TestSuite column values (same as auto mode A)
                self._convert_to_xml_with_testsuite(
                    df, sheet_name, output_dir, excel_stem,
                    has_external_id, has_importance, has_precondition, precondition_col
                )
            else:
                # No suite column — use sheet name as suite name
                self._convert_to_xml_single_testsuite(
                    df, sheet_name, output_dir, excel_stem,
                    has_external_id, has_importance, has_precondition, precondition_col,
                    suite_name=sheet_name
                )
        else:
            # Auto mode (default — original behavior)
            if has_testsuite:
                self._convert_to_xml_with_testsuite(
                    df, sheet_name, output_dir, excel_stem,
                    has_external_id, has_importance, has_precondition, precondition_col
                )
            else:
                self._convert_to_xml_testcases_only(
                    df, sheet_name, output_dir, excel_stem,
                    has_external_id, has_importance, has_precondition, precondition_col
                )

    def _convert_to_xml_with_testsuite(
        self, df, sheet_name, output_dir, excel_stem,
        has_external_id, has_importance, has_precondition, precondition_col
    ):
        """
        Mode A — TestSuite present.
        Root: <testsuite name="SUITE_NAME">
          <node_order>
          <details>
          <testcase ...> ...
        One file per unique testsuite value.
        """
        # Group rows by testsuite (forward-fill suite name)
        df = df.copy()
        df["_suite"] = df["TestSuite"].where(pd.notnull(df["TestSuite"])).ffill()

        suite_order = 0
        for suite_name, group in df.groupby("_suite", sort=False):
            suite_order += 1
            root = Element("testsuite", name=str(suite_name).strip())

            node_order_el = SubElement(root, "node_order")
            node_order_el.text = _cdata(str(suite_order))
            details_el = SubElement(root, "details")
            details_el.text = _cdata("")

            current_tc = None
            current_steps = None
            step_count = 0

            for _, row in group.iterrows():
                if pd.notnull(row.get("Name")):
                    current_tc = _build_testcase_element(
                        root, row,
                        has_external_id, has_precondition, has_importance, precondition_col
                    )
                    current_steps = SubElement(current_tc, "steps")
                    step_count = 0

                if (current_tc is not None
                        and pd.notnull(row.get("Action"))
                        and pd.notnull(row.get("ExpectedResults"))):
                    step_count += 1
                    _add_step(current_steps, step_count, row["Action"], row["ExpectedResults"])

            # Sanitize suite name for filename
            safe_suite = "".join(c if c.isalnum() or c in " _-" else "_" for c in str(suite_name))
            safe_suite = safe_suite.strip().replace(" ", "_")
            file_stem = f"{excel_stem}_{sheet_name}_{safe_suite}"
            out_path = _next_serial_path(output_dir, file_stem)

            with open(out_path, "w", encoding="utf-8") as f:
                f.write(_pretty_xml(root))
            print(f"XML (testsuite) saved: {out_path}")

    def _convert_to_xml_testcases_only(
        self, df, sheet_name, output_dir, excel_stem,
        has_external_id, has_importance, has_precondition, precondition_col
    ):
        """
        Mode B — No TestSuite.
        Root: <testcases>
          <testcase ...> ...
        One file for the whole sheet.
        """
        root = Element("testcases")
        current_tc = None
        current_steps = None
        step_count = 0

        for _, row in df.iterrows():
            if pd.notnull(row.get("Name")):
                current_tc = _build_testcase_element(
                    root, row,
                    has_external_id, has_precondition, has_importance, precondition_col
                )
                current_steps = SubElement(current_tc, "steps")
                step_count = 0

            if (current_tc is not None
                    and pd.notnull(row.get("Action"))
                    and pd.notnull(row.get("ExpectedResults"))):
                step_count += 1
                _add_step(current_steps, step_count, row["Action"], row["ExpectedResults"])

        file_stem = f"{excel_stem}_{sheet_name}"
        out_path = _next_serial_path(output_dir, file_stem)

        with open(out_path, "w", encoding="utf-8") as f:
            f.write(_pretty_xml(root))
        print(f"XML (testcases) saved: {out_path}")

    def _convert_to_xml_single_testsuite(
        self, df, sheet_name, output_dir, excel_stem,
        has_external_id, has_importance, has_precondition, precondition_col,
        suite_name: str = "TestSuite"
    ):
        """
        Mode C — Forced single testsuite.
        All test cases wrapped under one <testsuite name="SUITE_NAME">.
        Ignores TestSuite column values.
        """
        root = Element("testsuite", name=suite_name.strip())

        node_order_el = SubElement(root, "node_order")
        node_order_el.text = _cdata("1")
        details_el = SubElement(root, "details")
        details_el.text = _cdata("")

        current_tc = None
        current_steps = None
        step_count = 0

        for _, row in df.iterrows():
            if pd.notnull(row.get("Name")):
                current_tc = _build_testcase_element(
                    root, row,
                    has_external_id, has_precondition, has_importance, precondition_col
                )
                current_steps = SubElement(current_tc, "steps")
                step_count = 0

            if (current_tc is not None
                    and pd.notnull(row.get("Action"))
                    and pd.notnull(row.get("ExpectedResults"))):
                step_count += 1
                _add_step(current_steps, step_count, row["Action"], row["ExpectedResults"])

        safe_name = "".join(c if c.isalnum() or c in " _-" else "_" for c in suite_name)
        safe_name = safe_name.strip().replace(" ", "_")
        file_stem = f"{excel_stem}_{sheet_name}_{safe_name}"
        out_path = _next_serial_path(output_dir, file_stem)

        with open(out_path, "w", encoding="utf-8") as f:
            f.write(_pretty_xml(root))
        print(f"XML (testsuite forced) saved: {out_path}")

    # -----------------------------------------------------------------------
    # Excel → Markdown
    # -----------------------------------------------------------------------
    def convert_to_markdown(self, excel_file_path: str, sheet_name: str,
                             split_testcases: bool = True) -> None:
        try:
            df = pd.read_excel(excel_file_path, sheet_name=sheet_name)
        except Exception as e:
            print(f"Error reading Excel: {e}")
            sys.exit(1)

        has_testsuite    = "TestSuite" in df.columns
        has_importance   = "Importance" in df.columns
        precondition_col = "PreCondition" if "PreCondition" in df.columns else "Precondition"
        has_precondition = precondition_col in df.columns

        excel_abs  = os.path.abspath(excel_file_path)
        excel_dir  = os.path.dirname(excel_abs)
        excel_stem = os.path.splitext(os.path.basename(excel_abs))[0]
        output_dir = os.path.join(excel_dir, excel_stem, sheet_name)
        os.makedirs(output_dir, exist_ok=True)

        current_suite    = None
        current_tc_name  = None
        markdown_buf     = ""
        step_counter     = 1

        def _flush(name: str, content: str):
            n = 1
            while os.path.exists(os.path.join(output_dir, f"{name}_{n}.md")):
                n += 1
            with open(os.path.join(output_dir, f"{name}_{n}.md"), "w", encoding="utf-8") as f:
                f.write(content)

        for _, row in df.iterrows():
            # TestSuite change
            if has_testsuite and pd.notnull(row.get("TestSuite")):
                new_suite = str(row["TestSuite"]).strip()
                if new_suite != current_suite:
                    current_suite = new_suite
                    if not split_testcases:
                        markdown_buf += f"\n# TestSuite: {current_suite}\n"

            # New TestCase
            if pd.notnull(row.get("Name")):
                if split_testcases and current_tc_name is not None:
                    _flush(current_tc_name, markdown_buf)
                    markdown_buf = ""

                current_tc_name = str(row["Name"]).strip()
                step_counter = 1

                if split_testcases and current_suite:
                    markdown_buf += f"# TestSuite: {current_suite}\n"
                markdown_buf += f"## {current_tc_name}\n"

                if pd.notnull(row.get("Summary")):
                    markdown_buf += f"\n**Summary:** {row['Summary']}\n"

                if has_importance and pd.notnull(row.get("Importance")):
                    imp_label = str(row["Importance"]).strip()
                    imp_num   = _resolve_importance(imp_label)
                    label_map = {"3": "High", "2": "Medium", "1": "Low"}
                    markdown_buf += f"\n**Importance:** {label_map.get(imp_num, imp_label)}\n"

                if has_precondition and pd.notnull(row.get(precondition_col)):
                    markdown_buf += f"\n**PreCondition:**\n\n{row[precondition_col]}\n"

            # Step
            if pd.notnull(row.get("Action")) and pd.notnull(row.get("ExpectedResults")):
                markdown_buf += (
                    f"\n### Step {step_counter}"
                    f"\n- **Action:** {row['Action']}"
                    f"\n- **Expected:** {row['ExpectedResults']}\n"
                )
                step_counter += 1

        # Flush last
        if split_testcases and current_tc_name:
            _flush(current_tc_name, markdown_buf)
        elif not split_testcases:
            n = 1
            while os.path.exists(os.path.join(output_dir, f"{excel_stem}_{n}.md")):
                n += 1
            with open(os.path.join(output_dir, f"{excel_stem}_{n}.md"), "w", encoding="utf-8") as f:
                f.write(markdown_buf)

        print(f"Markdown saved in: {output_dir}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _build_argparser():
    import argparse
    parser = argparse.ArgumentParser(
        prog="converter.py",
        description="TestLink Excel ↔ XML / Markdown Converter",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # XML (auto mode — detect from TestSuite column)
  python converter.py data.xlsx Sheet1

  # XML (force testcases root, ignore TestSuite column)
  python converter.py data.xlsx Sheet1 --mode testcases

  # XML (force testsuite with custom name)
  python converter.py data.xlsx Sheet1 --mode testsuite --suite-name "My Suite"

  # Markdown (split each TC into separate file)
  python converter.py -m data.xlsx Sheet1
  python converter.py -m data.xlsx Sheet1 --split

  # Markdown (single file, no split)
  python converter.py -m data.xlsx Sheet1 --no-split
"""
    )
    parser.add_argument("file_path", help="Excel file path (.xlsx)")
    parser.add_argument("sheet_name", help="Sheet name to read")
    parser.add_argument("-m", "--markdown", action="store_true",
                        help="Output Markdown instead of XML")
    parser.add_argument("--mode", choices=["auto", "testcases", "testsuite"],
                        default="auto",
                        help="XML output mode: auto (default) | testcases | testsuite")
    parser.add_argument("--suite-name", dest="suite_name", default=None,
                        help="Suite name when --mode testsuite (wraps all TCs under one suite)")
    parser.add_argument("--split", dest="split", action="store_true", default=None,
                        help="Split each test case into separate MD file")
    parser.add_argument("--no-split", dest="split", action="store_false",
                        help="Write all test cases to a single MD file")
    return parser


if __name__ == "__main__":
    parser = _build_argparser()
    args = parser.parse_args()
    converter = Converter()

    if args.markdown:
        # Markdown mode
        if args.split is None:
            # Not specified via flag — ask interactively
            answer = input("Split each test case into separate file? (y/n): ").strip().lower()
            split = (answer == "y")
        else:
            split = args.split
        converter.convert_to_markdown(args.file_path, args.sheet_name,
                                      split_testcases=split)
    else:
        # XML mode
        converter.convert_to_xml(args.file_path, args.sheet_name,
                                 xml_mode=args.mode,
                                 force_suite_name=args.suite_name)
