# Business Hours

- Reference (help portal, JS-rendered): <https://help.zoho.com/portal/en/kb/desk/general-settings/articles/setting-up-business-hours>
- Captured: 2026-05-08

> Structured brief; the help-portal article is JS-rendered.

## What it is

A **Business Hours set** declares the days and time ranges your support
team is operational, plus the timezone those hours are interpreted in.
It is referenced by:

- **SLAs** (response/resolution timers pause outside business hours)
- **Supervisor Rules** with time-based criteria
- **Blueprint** transitions that require an SLA-aware deadline
- **Auto-response messages** that show different copy off-hours
- **Reports** that compute "first response time during business hours"

## Where it lives

`Setup` -> `General` -> `Business Hours` (org-level), with per-department
scoping. Multiple sets are supported — pick the right one when
configuring an SLA / rule.

## Concepts

- **Name** + **timezone**.
- **Working days**: any subset of Mon-Sun, with day-specific shift times
  (single shift or split shifts e.g. 9-13 and 14-18).
- **Break / lunch hours** (shift gaps).
- **Holiday list association**: which Holiday List to subtract from the
  timer.
- **24x5 / 24x7 / custom presets** to seed common patterns.

## API surface

First-class CRUD — see `docs/zohodesk/features/18-api.md`:

- `Create business hours set`, `Get`, `Update`, `Delete`, `List business
  hour sets`
- `List associated automation rules` — find what depends on a given set
  before editing/deleting it.

## Test strategy hooks

- Timezone correctness: a set in `Asia/Kolkata` correctly pauses an SLA
  timer at the right wall-clock time when the requestor is in `UTC`.
- DST: shifts that straddle a DST change neither double-count nor lose
  time.
- Split shifts: SLA timer pauses across the lunch break and resumes
  exactly at shift restart.
- Holidays: subtracted only when the associated Holiday List contains the
  date; per-day half-holidays (if used) are handled.
- "List associated automation rules" returns all consumers (SLAs,
  Supervisor Rules, Blueprints) that reference the set.
