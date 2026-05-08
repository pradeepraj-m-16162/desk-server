"""Consolidate every per-feature workbook into a single Excel file.

Reads each <feature>.csv (already produced by `_build_all.py`) and emits
`all-features.xlsx` with:

  - one sheet per feature (id'd by the prefix)
  - a leading 'Index' sheet listing every feature, file, and case count
  - a 'Combined' sheet that contains every test case across all features

Run after `_build_all.py`.
"""
from __future__ import annotations

import csv
import pathlib
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _common import HEADERS  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent

# (sheet name, feature label, source csv)
FEATURES = [
    ("SLA", "Service Level Agreements", "sla.csv"),
    ("Workflows", "Workflows", "wf.csv"),
    ("Assignment Rules", "Assignment Rules", "ar.csv"),
    ("Blueprint", "Blueprint", "bp.csv"),
    ("Macros", "Macros", "mac.csv"),
    ("Supervisor Rules", "Supervisor Rules", "sup.csv"),
    ("Support Plans", "Support Plans", "sp.csv"),
    ("Schedules", "Schedules", "sch.csv"),
    ("Skills", "Skills", "sk.csv"),
    ("Email Templates", "Email Templates", "et.csv"),
    ("Business Hours", "Business Hours", "bh.csv"),
    ("Holiday Lists", "Holiday Lists", "hl.csv"),
    ("Audit Log", "Audit Log", "al.csv"),
    ("API", "API (cross-cutting)", "api.csv"),
]

HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
BODY_FONT = Font(name="Calibri", size=10)
WRAP = Alignment(wrap_text=True, vertical="top")
THIN = Side(border_style="thin", color="BFBFBF")
BORDER = Border(top=THIN, left=THIN, right=THIN, bottom=THIN)
CAT_FILL = {
    "Positive": PatternFill("solid", fgColor="E2EFDA"),
    "Negative": PatternFill("solid", fgColor="FCE4D6"),
    "Boundary": PatternFill("solid", fgColor="FFF2CC"),
}
PRI_FILL = {
    "P0": PatternFill("solid", fgColor="F8CBAD"),
    "P1": PatternFill("solid", fgColor="FFE699"),
    "P2": PatternFill("solid", fgColor="DDEBF7"),
    "P3": PatternFill("solid", fgColor="EDEDED"),
}
WIDTHS = {
    "ID": 12, "Module": 22, "Capability": 38, "Category": 11, "Size": 6,
    "Priority": 9, "Preconditions": 36, "Steps": 60, "Expected Result": 60,
    "API Endpoint": 38, "OAuth Scope": 22, "Document Ref": 22, "Status": 12,
    "Notes": 28,
}


def _style_header(ws, row: int = 1) -> None:
    for col_idx in range(1, len(HEADERS) + 1):
        c = ws.cell(row=row, column=col_idx)
        c.fill = HEADER_FILL
        c.font = HEADER_FONT
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        c.border = BORDER


def _style_body(ws, start_row: int) -> None:
    for row_idx in range(start_row, ws.max_row + 1):
        for col_idx in range(1, len(HEADERS) + 1):
            c = ws.cell(row=row_idx, column=col_idx)
            c.font = BODY_FONT
            c.alignment = WRAP
            c.border = BORDER
        cat = ws.cell(row=row_idx, column=HEADERS.index("Category") + 1).value
        if cat in CAT_FILL:
            ws.cell(row=row_idx, column=HEADERS.index("Category") + 1).fill = CAT_FILL[cat]
        pri = ws.cell(row=row_idx, column=HEADERS.index("Priority") + 1).value
        if pri in PRI_FILL:
            ws.cell(row=row_idx, column=HEADERS.index("Priority") + 1).fill = PRI_FILL[pri]
    for col_idx, h in enumerate(HEADERS, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = WIDTHS.get(h, 18)


def _read_csv(path: pathlib.Path) -> list[dict]:
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main() -> int:
    wb = Workbook()
    idx_ws = wb.active
    idx_ws.title = "Index"

    idx_ws.append(["Zoho Desk - Consolidated test-case inventory"])
    idx_ws["A1"].font = Font(bold=True, size=14)
    idx_ws.append([])
    idx_ws.append(["Feature", "Sheet name", "Source CSV", "Cases"])
    for c in idx_ws[3]:
        c.fill = HEADER_FILL
        c.font = HEADER_FONT
        c.alignment = Alignment(horizontal="center")
        c.border = BORDER

    combined: list[dict] = []
    summary_rows: list[tuple[str, str, str, int]] = []

    for sheet_name, feature_label, csv_name in FEATURES:
        path = HERE / csv_name
        if not path.exists():
            print(f"SKIP missing {csv_name}", file=sys.stderr)
            continue
        rows = _read_csv(path)
        combined.extend(rows)
        summary_rows.append((feature_label, sheet_name, csv_name, len(rows)))

        ws = wb.create_sheet(sheet_name[:31])
        ws.append(HEADERS)
        _style_header(ws)
        for r in rows:
            ws.append([r.get(h, "") for h in HEADERS])
        _style_body(ws, 2)
        ws.freeze_panes = "C2"
        ws.auto_filter.ref = ws.dimensions

    for label, sheet_name, csv_name, n in summary_rows:
        idx_ws.append([label, sheet_name, csv_name, n])
    idx_ws.append([])
    idx_ws.append(["TOTAL", "", "", sum(r[3] for r in summary_rows)])
    idx_ws[idx_ws.max_row][0].font = Font(bold=True)
    idx_ws[idx_ws.max_row][3].font = Font(bold=True)
    idx_ws.column_dimensions["A"].width = 30
    idx_ws.column_dimensions["B"].width = 22
    idx_ws.column_dimensions["C"].width = 22
    idx_ws.column_dimensions["D"].width = 10

    combo = wb.create_sheet("Combined")
    combo.append(HEADERS)
    _style_header(combo)
    for r in combined:
        combo.append([r.get(h, "") for h in HEADERS])
    _style_body(combo, 2)
    combo.freeze_panes = "C2"
    combo.auto_filter.ref = combo.dimensions

    out = HERE / "all-features.xlsx"
    wb.save(out)
    total = sum(r[3] for r in summary_rows)
    print(f"Wrote {out} - {len(summary_rows)} feature sheets + Combined ({total} cases).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
