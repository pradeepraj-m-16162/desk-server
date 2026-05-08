# Zoho Desk - test-case workbooks

A test-case matrix for every Zoho Desk feature surface this team is
working on, generated from per-feature Python source-of-truth files.

## Inventory

| # | Feature | Cases | Excel | CSV | Builder |
|---|---------|------:|-------|-----|---------|
| 1 | **SLA** | 150 | [`sla.xlsx`](sla.xlsx) | [`sla.csv`](sla.csv) | [`_build_sla.py`](_build_sla.py) |
| 2 | **Workflows** | 127 | [`wf.xlsx`](wf.xlsx) | [`wf.csv`](wf.csv) | [`_build_workflows.py`](_build_workflows.py) |
| 3 | **Assignment Rules** | 64 | [`ar.xlsx`](ar.xlsx) | [`ar.csv`](ar.csv) | [`_build_assignment_rules.py`](_build_assignment_rules.py) |
| 4 | **Blueprint** | 48 | [`bp.xlsx`](bp.xlsx) | [`bp.csv`](bp.csv) | [`_build_blueprint.py`](_build_blueprint.py) |
| 5 | **Macros** | 42 | [`mac.xlsx`](mac.xlsx) | [`mac.csv`](mac.csv) | [`_build_macros.py`](_build_macros.py) |
| 6 | **Supervisor Rules** | 36 | [`sup.xlsx`](sup.xlsx) | [`sup.csv`](sup.csv) | [`_build_supervisor.py`](_build_supervisor.py) |
| 7 | **Support Plans** | 33 | [`sp.xlsx`](sp.xlsx) | [`sp.csv`](sp.csv) | [`_build_support_plans.py`](_build_support_plans.py) |
| 8 | **Schedules** | 29 | [`sch.xlsx`](sch.xlsx) | [`sch.csv`](sch.csv) | [`_build_schedules.py`](_build_schedules.py) |
| 9 | **Skills** | 43 | [`sk.xlsx`](sk.xlsx) | [`sk.csv`](sk.csv) | [`_build_skills.py`](_build_skills.py) |
| 10 | **Email Templates** | 35 | [`et.xlsx`](et.xlsx) | [`et.csv`](et.csv) | [`_build_email_templates.py`](_build_email_templates.py) |
| 11 | **Business Hours** | 33 | [`bh.xlsx`](bh.xlsx) | [`bh.csv`](bh.csv) | [`_build_business_hours.py`](_build_business_hours.py) |
| 12 | **Holiday Lists** | 26 | [`hl.xlsx`](hl.xlsx) | [`hl.csv`](hl.csv) | [`_build_holiday_lists.py`](_build_holiday_lists.py) |
| 13 | **Audit Log** | 35 | [`al.xlsx`](al.xlsx) | [`al.csv`](al.csv) | [`_build_audit_log.py`](_build_audit_log.py) |
| 14 | **API (cross-cutting)** | 43 | [`api.xlsx`](api.xlsx) | [`api.csv`](api.csv) | [`_build_api.py`](_build_api.py) |
| | **Total** | **744** | | | |

Plus a single consolidated workbook:

- [`all-features.xlsx`](all-features.xlsx) - 14 feature sheets + a
  `Combined` sheet (every test case, all features) + an `Index` sheet.

## Workbook structure

Every per-feature `*.xlsx` has three sheets:

- **Test Cases** - the matrix. Frozen header, autofilter, color-coded by
  Category (green / red / yellow) and Priority (P0..P3).
- **Coverage** - row counts by Module, Category, Priority, Size.
- **Legend** - explanation of every column.

## Schema (workbook columns)

| Column | Notes |
|--------|-------|
| `ID` | Stable id `TC-<feature>-NNN`. |
| `Module` | Logical grouping (CRUD-*, Validation, Permission, Profile, Execution-*, Looping, Edge, ...). |
| `Capability` | One-line description of what is tested. |
| `Category` | Positive / Negative / Boundary. |
| `Size` | S / M / L (relative effort). |
| `Priority` | P0 (release-gating) / P1 / P2 / P3. |
| `Preconditions` | Environment / authorization / data assumed already in place. |
| `Steps` | Numbered, run-in-order. |
| `Expected Result` | Pass criterion. |
| `API Endpoint` | Method + path under test (where API-driven). |
| `OAuth Scope` | Required OAuth scope. |
| `Document Ref` | Source feature/spec doc the case traces back to. |
| `Status` | Filled by the tester (Verified / Pass / Fail / Blocked). |
| `Notes` | Free-form (defect ID, deviation from doc, env quirks). |

## How to (re)generate

Single feature:

```bash
python3 docs/zohodesk/test-cases/_build_<feature>.py
```

All features at once:

```bash
python3 docs/zohodesk/test-cases/_build_all.py
python3 docs/zohodesk/test-cases/_build_all_in_one.py   # consolidated workbook
```

Each builder is self-contained Python: edit the `CASES` list, re-run,
and both the CSV and the XLSX are rewritten from a single source of
truth.

## Cross-feature looping references

Wherever an automation feature can chain into another (Workflow ->
Assignment Rule -> SLA -> Supervisor -> Blueprint -> Macro -> Custom
Function), the relevant cases are tagged in `Module = Looping` and link
back to the team's existing TC-001..TC-037 chaining matrix. In
particular:

- `wf.xlsx` -> `Looping` mirrors all 37 chaining cases (TC-001..TC-037)
  with the same expected behaviour and the same doc-deviation flags.
- `sla.xlsx` -> `Looping` mirrors TC-033/TC-034 (SLA escalation field
  updates do **not** re-trigger workflows) plus blueprint, macro,
  supervisor, and CF interactions.
- `ar.xlsx`, `bp.xlsx`, `mac.xlsx`, `sup.xlsx`, `sch.xlsx`, `sk.xlsx`
  each carry the relevant subset.

## Trademarks

Zoho product names, screenshots, and verbatim copy belong to Zoho
Corporation. The matrix is for offline reference and test-case generation.
