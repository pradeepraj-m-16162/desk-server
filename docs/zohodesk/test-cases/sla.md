# SLA test cases (Zoho Desk)

A 150-case test matrix for the Zoho Desk **Service Level Agreement**
feature, built from:

- the user-supplied internal SLA REST API spec — captured in
  `../features/06a-sla-api-spec.md`
- the SLA feature brief — `../features/06-sla.md`
- the team's existing Workflow chaining sheet (TC-001..TC-037) which
  defines the looping / chaining semantics this matrix mirrors.

## Files

| File | Purpose |
|------|---------|
| `sla.xlsx` | Excel workbook — three sheets: **Test Cases**, **Coverage**, **Legend**. Frozen header row, autofilter, color-coded by Category and Priority. Open with Excel / Google Sheets / LibreOffice. |
| `sla.csv` | UTF-8 (BOM) CSV with the same Test Cases content. Imports cleanly into Sheets, Excel, Jira / Xray, TestRail, qTest, Zephyr. |
| `_build_sla.py` | The Python source of truth. Edit the `CASES` list and re-run to regenerate both the CSV and XLSX from a single canonical spec. |

## Coverage at a glance

| Module | # |
|--------|---|
| CRUD-Create | 14 |
| CRUD-Read | 9 |
| CRUD-Update | 10 |
| CRUD-Delete | 6 |
| CRUD-Reorder | 5 |
| CRUD-Targets | 12 |
| Validation | 12 |
| Permission (OAuth scopes, cross-tenant) | 10 |
| Profile (UI/role-based) | 8 |
| Execution - Timer | 10 |
| Execution - Escalation | 12 |
| Execution - Business Hours / Holidays / DST | 8 |
| Execution - Precedence (Default SLA, multiple match, Support Plan) | 6 |
| Looping (SLA <-> Workflow / Supervisor / Blueprint / Macro / CF / Direct Assignment) | 12 |
| EscalationStatus (`/api/v1/sla/escalationStatus`) | 6 |
| Edge (rate limit, concurrency, i18n, audit, migration, ...) | 10 |
| **Total** | **150** |

| Category | # | | Priority | # |
|----------|---|---|----------|---|
| Positive | 84 | | P0 | 68 |
| Negative | 55 | | P1 | 58 |
| Boundary | 11 | | P2 | 22 |
| | | | P3 | 2 |

## Schema (workbook columns)

| Column | Notes |
|--------|-------|
| `ID` | Stable id `TC-SLA-NNN`. |
| `Module` | Logical grouping (see table above). |
| `Capability` | One-line description. |
| `Category` | Positive / Negative / Boundary. |
| `Size` | S / M / L relative effort. |
| `Priority` | P0 (release-gating) / P1 / P2 / P3. |
| `Preconditions` | What must already be in place. |
| `Steps` | Numbered, run-in-order. |
| `Expected Result` | Pass criterion. |
| `API Endpoint` | Method + path under test. |
| `OAuth Scope` | Required OAuth scope per `06a-sla-api-spec.md`. |
| `Document Ref` | Source-of-truth file. |
| `Status` | Tester fills (Verified / Pass / Fail / Blocked). |
| `Notes` | Free-form: defect ID, deviation from doc, etc. |

## What the matrix covers (highlights)

- **CRUD - Create**: happy paths (single + multi-target, criteria,
  `executeOnlyWithAccount`, `calculateDueDateFromTicketCreatedTime`,
  `executeOn.events` per-event), validation negatives (missing `name`,
  `departmentId`, `targets`, response > resolution, duplicate name in
  same dept, invalid time unit).
- **CRUD - Read / List / Meta**: pagination boundaries (`limit` 0/1/100/101
  on `/sla`, 0/1/50/51 on `/SLAsMetaInfo`), `status` filter, missing
  `departmentId`.
- **CRUD - Update**: `targets` replace-all semantics, `isActive` flip,
  `executeOn.events` change, mid-flight target shortening, immutable
  `departmentId`, empty body.
- **CRUD - Delete**: in-use behaviour, default SLA un-deletable,
  Support-Plan-bound SLA un-deletable, idempotency.
- **CRUD - Reorder**: subset rejection, alien id rejection, duplicates,
  first-match precedence at runtime.
- **CRUD - Targets**: add/update/delete target, `whenToEscalate` range
  (-45/0/+30), empty-recipient rejection, BH binding, last-target deletion,
  cross-dept agentId rejection.
- **Validation**: name length 0/200/201, XSS hardening,
  `executeOn.events` enum, `triggerFieldInfo.type`/`fieldIds`,
  `resolutionDueIn` <= 0, `whenToEscalate` int-vs-string, template id
  cross-dept, server-computed `totalRecepientsCount`.
- **Permission**: every endpoint with the **wrong** OAuth scope plus
  expired token, missing/wrong `orgId`, cross-tenant id, Light Agent
  write attempts, separate `Desk.automations.UPDATE` for
  `escalationStatus`.
- **Profile**: Administrator / Supervisor / custom profile with &
  without "Manage Automation" / Light Agent / department-scoped admin /
  multi-department admin / Audit Log capture.
- **Execution - Timer**: `responseDueDate` set on CREATE, first-response
  freeze, overdue flip, `isResponseDueInOnlyForFirstResponse` true vs
  false, `calculateDueDateFromTicketCreatedTime`, On-Hold pause/resume,
  Closed/Reopen, priority change re-binding.
- **Execution - Escalation**: -30/0/+30 firing, idempotency, skipped on
  closed ticket, owner / priority field updates, `PRIMARY_CONTACT`
  recipient, `isEscalatedOnlyDuringBusinessHours` true vs false,
  multi-recipient de-dup, missing template graceful handling.
- **Execution - Business Hours**: Friday-evening rollover to Monday,
  holiday skip, split shift, DST forward & backward, 24x7 target,
  TZ-different-from-agent, mid-flight holiday list change.
- **Execution - Precedence**: Default SLA fallback, multi-match first
  wins, Support Plan SLA supersedes department SLA,
  `executeOnlyWithAccount` with no account, inactive SLA skip.
- **Looping (mirrors TC-033/TC-034)**: SLA escalation field updates do
  NOT re-trigger Workflow Rules (system change semantics); SLA actions
  *do* surface to Supervisor scans next cycle; SLA -> Blueprint state
  conflict; Macros stay manual-only; Workflow -> SLA re-evaluation;
  Workflow `Send Email Reply` freezes response timer; SLA loop guard
  via CF; Direct-Assignment-induced department move re-binds SLA.
- **EscalationStatus**: ACTIVE/INACTIVE toggle effects on firing,
  separate `Desk.automations.*` scope, validation negatives.
- **Edge**: bulk-50 create, 429 rate-limit handling, concurrent PATCH,
  department deletion with SLAs, import/export round-trip, non-ASCII
  names, large recipient fan-out, server-time anchor, optional-field
  defaults, audit log delete-then-recreate.

## How to (re)generate

```bash
python3 docs/zohodesk/test-cases/_build_sla.py
```

The script is idempotent — edit the `CASES` list in `_build_sla.py` to
add, remove, or reorder cases, re-run, and both `sla.csv` and
`sla.xlsx` are rewritten from the single source of truth.
