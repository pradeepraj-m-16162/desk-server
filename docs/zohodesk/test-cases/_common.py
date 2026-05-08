"""
Shared helpers for every Zoho Desk per-feature test-case builder.

Every `_build_<feature>.py` defines a list of `TC` instances, then calls
`build(prefix, feature_label, cases, out_dir)` to emit:

    <feature>.csv    UTF-8 (BOM) CSV; opens in Excel / Sheets / Jira-Xray
                     / TestRail / qTest / Zephyr.
    <feature>.xlsx   3-sheet workbook (Test Cases / Coverage / Legend) with
                     frozen header, autofilter, and Category/Priority
                     color-coding.

The schema is identical across features so the workbooks can be compared
side by side and consolidated.
"""
from __future__ import annotations

import csv
import io
import pathlib
from dataclasses import dataclass, asdict
from typing import Iterable

HEADERS = [
    "ID",
    "Module",
    "Capability",
    "Category",
    "Size",
    "Priority",
    "Preconditions",
    "Steps",
    "Expected Result",
    "API Endpoint",
    "OAuth Scope",
    "Document Ref",
    "Status",
    "Notes",
]


@dataclass
class TC:
    module: str
    capability: str
    category: str
    size: str
    priority: str
    preconditions: str
    steps: str
    expected: str
    endpoint: str = ""
    scope: str = ""
    doc_ref: str = ""
    status: str = ""
    notes: str = ""


def steps(*lines: str) -> str:
    return "\n".join(f"{i+1}. {ln}" for i, ln in enumerate(lines))


def _assign_ids(prefix: str, cases: Iterable[TC]) -> list[dict]:
    out = []
    for i, c in enumerate(cases, start=1):
        d = asdict(c)
        out.append({
            "ID": f"TC-{prefix}-{i:03d}",
            "Module": d["module"],
            "Capability": d["capability"],
            "Category": d["category"],
            "Size": d["size"],
            "Priority": d["priority"],
            "Preconditions": d["preconditions"],
            "Steps": d["steps"],
            "Expected Result": d["expected"],
            "API Endpoint": d["endpoint"],
            "OAuth Scope": d["scope"],
            "Document Ref": d["doc_ref"],
            "Status": d["status"],
            "Notes": d["notes"],
        })
    return out


def _write_csv(rows: list[dict], path: pathlib.Path) -> None:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=HEADERS, quoting=csv.QUOTE_ALL)
    w.writeheader()
    for r in rows:
        w.writerow(r)
    path.write_bytes(b"\xef\xbb\xbf" + buf.getvalue().encode("utf-8"))


def _write_xlsx(rows: list[dict], feature_label: str, path: pathlib.Path) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ws = wb.active
    ws.title = "Test Cases"

    header_fill = PatternFill("solid", fgColor="1F4E79")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10)
    wrap = Alignment(wrap_text=True, vertical="top")
    thin = Side(border_style="thin", color="BFBFBF")
    border = Border(top=thin, left=thin, right=thin, bottom=thin)

    cat_fill = {
        "Positive": PatternFill("solid", fgColor="E2EFDA"),
        "Negative": PatternFill("solid", fgColor="FCE4D6"),
        "Boundary": PatternFill("solid", fgColor="FFF2CC"),
    }
    pri_fill = {
        "P0": PatternFill("solid", fgColor="F8CBAD"),
        "P1": PatternFill("solid", fgColor="FFE699"),
        "P2": PatternFill("solid", fgColor="DDEBF7"),
        "P3": PatternFill("solid", fgColor="EDEDED"),
    }

    ws.append(HEADERS)
    for col_idx in range(1, len(HEADERS) + 1):
        c = ws.cell(row=1, column=col_idx)
        c.fill = header_fill
        c.font = header_font
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        c.border = border

    for r in rows:
        ws.append([r[h] for h in HEADERS])

    for row_idx in range(2, ws.max_row + 1):
        for col_idx in range(1, len(HEADERS) + 1):
            c = ws.cell(row=row_idx, column=col_idx)
            c.font = body_font
            c.alignment = wrap
            c.border = border
        cat = ws.cell(row=row_idx, column=HEADERS.index("Category") + 1).value
        if cat in cat_fill:
            ws.cell(row=row_idx, column=HEADERS.index("Category") + 1).fill = cat_fill[cat]
        pri = ws.cell(row=row_idx, column=HEADERS.index("Priority") + 1).value
        if pri in pri_fill:
            ws.cell(row=row_idx, column=HEADERS.index("Priority") + 1).fill = pri_fill[pri]

    widths = {
        "ID": 12, "Module": 22, "Capability": 38, "Category": 11, "Size": 6,
        "Priority": 9, "Preconditions": 36, "Steps": 60, "Expected Result": 60,
        "API Endpoint": 38, "OAuth Scope": 22, "Document Ref": 22, "Status": 12,
        "Notes": 28,
    }
    for col_idx, h in enumerate(HEADERS, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = widths.get(h, 18)
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions

    cov = wb.create_sheet("Coverage")
    cov.append([f"{feature_label} - Coverage", "", ""])
    cov["A1"].font = Font(bold=True, size=12)
    cov.append(["Dimension", "Value", "Count"])
    for c in cov[2]:
        c.fill = header_fill
        c.font = header_font
        c.alignment = Alignment(horizontal="center")
        c.border = border

    def tally(field: str) -> dict:
        out: dict = {}
        for r in rows:
            v = r[field] or "(blank)"
            out[v] = out.get(v, 0) + 1
        return dict(sorted(out.items(), key=lambda kv: -kv[1]))

    for dim in ("Module", "Category", "Priority", "Size"):
        for v, n in tally(dim).items():
            cov.append([dim, v, n])
        cov.append(["", "", ""])
    cov.append(["Total cases", "", len(rows)])
    cov.column_dimensions["A"].width = 18
    cov.column_dimensions["B"].width = 32
    cov.column_dimensions["C"].width = 10

    leg = wb.create_sheet("Legend")
    leg.append([f"{feature_label} - Legend", ""])
    leg["A1"].font = Font(bold=True, size=12)
    leg.append(["Column", "Meaning"])
    for c in leg[2]:
        c.fill = header_fill
        c.font = header_font
        c.alignment = Alignment(horizontal="center")
        c.border = border
    LEGEND = [
        ("ID", f"Stable identifier TC-<feature>-NNN."),
        ("Module", "Logical grouping (CRUD-*, Validation, Permission, Profile, Execution-*, Looping, Edge, ...)."),
        ("Capability", "One-line label of what is tested."),
        ("Category", "Positive / Negative / Boundary."),
        ("Size", "S/M/L relative effort. L cases need a fixture environment."),
        ("Priority", "P0 (release-gating) / P1 / P2 / P3."),
        ("Preconditions", "Environment / authorization / data assumed already in place."),
        ("Steps", "Numbered actions, run in order."),
        ("Expected Result", "Pass criterion."),
        ("API Endpoint", "Method + path under test (where the case is API-driven)."),
        ("OAuth Scope", "Scope required for the API call."),
        ("Document Ref", "Source feature/spec doc the case traces back to."),
        ("Status", "Filled by the tester (Verified / Pass / Fail / Blocked)."),
        ("Notes", "Free-form (defect ID, deviation from doc, env quirks)."),
    ]
    for row in LEGEND:
        leg.append(list(row))
    leg.column_dimensions["A"].width = 18
    leg.column_dimensions["B"].width = 100
    for r in leg.iter_rows(min_row=3, values_only=False):
        for c in r:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.font = body_font

    wb.save(path)


def build(prefix: str, feature_label: str, cases: list[TC], out_dir: pathlib.Path) -> int:
    """Emit `<prefix>.csv` and `<prefix>.xlsx` (lowercased) into `out_dir`."""
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = _assign_ids(prefix, cases)
    slug = prefix.lower().replace("_", "-")
    _write_csv(rows, out_dir / f"{slug}.csv")
    _write_xlsx(rows, feature_label, out_dir / f"{slug}.xlsx")
    print(f"[{prefix}] {len(rows)} cases -> {slug}.csv / {slug}.xlsx")
    counts: dict[str, int] = {}
    for r in rows:
        counts[r["Module"]] = counts.get(r["Module"], 0) + 1
    for k, v in sorted(counts.items()):
        print(f"  {k:28s} {v}")
    return len(rows)
