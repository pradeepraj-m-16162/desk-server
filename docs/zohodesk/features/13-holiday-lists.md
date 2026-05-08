# Holiday Lists

- Reference (help portal, JS-rendered): <https://help.zoho.com/portal/en/kb/desk/general-settings/articles/setting-up-holidays>
- Captured: 2026-05-08

> Structured brief; the help-portal article is JS-rendered.

## What it is

A **Holiday List** is a named collection of dates on which the support
operation is closed. A Holiday List is **associated with a Business Hours
set**; together they form the operational calendar against which SLA and
Supervisor Rule timers run.

## Where it lives

`Setup` -> `General` -> `Holidays`. Multiple lists can coexist (e.g.
*US Federal Holidays*, *India National Holidays*) and the appropriate one
is associated per Business Hours set / per region's department.

## Concepts

- **Name**.
- **Year scope** — entries are date-specific (e.g. `2026-12-25 Christmas`).
- **Recurring vs one-off**: lists typically need annual maintenance to
  add the next year's dates.
- **Half-day / full-day** treatment — depends on UI/API support; in the
  general case treat each entry as a full closed day unless a partial
  day is explicitly modelled.

## API surface

First-class CRUD — see `docs/zohodesk/features/18-api.md`:

- `Create holiday list`, `Get holiday list`, `Update holiday list`,
  `Delete holiday list`, `List holiday lists`.
- After mutation, refresh any Business Hours set that references the list
  so timers re-compute correctly.

## Test strategy hooks

- Date math: a holiday entry inside an SLA timer's window pauses the
  timer for that whole day in the Business Hours timezone.
- Cross-year boundary: a ticket SLA computed across Dec 25 -> Jan 1
  honors all holidays in between.
- Editing a Holiday List in active use: existing tickets with already-
  computed `dueDate` are recalculated (or not — confirm against intended
  product behaviour) when the list changes.
- Deletion: cannot delete a list while it's in use by a Business Hours
  set; the API returns the appropriate error code.
