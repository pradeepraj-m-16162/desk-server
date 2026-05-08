# Schedules

- Reference (help portal, JS-rendered): <https://help.zoho.com/portal/en/kb/desk/automation/schedules>
- Related marketing context: <https://www.zoho.com/desk/automation.html>
- Captured: 2026-05-08

> Structured brief; the help-portal article is JS-rendered.

## What it is

A **Schedule** is a time-driven automation that runs **independent of any
particular ticket event**. Where a Supervisor Rule scans tickets, a
Schedule simply runs at a moment in time and executes a Custom Function
(Deluge code), typically against API data, an external system, or
organisation-wide records.

Two flavours exist:

1. **One-time schedules** — fire once at a configured timestamp.
2. **Recurring schedules** — fire on a cron-style cadence (every N
   minutes/hours/days, weekly on certain days, monthly, etc.).

## Where it lives

`Setup` -> `Developer Space` -> `Schedules` (or `Setup` -> `Automation` ->
`Schedules` in newer UI revisions).

## Anatomy

- **Name** + **description**.
- **Schedule type**: one-time / recurring.
- **Start date-time**, **end date-time**, **cadence**.
- **Function to execute**: select a previously-defined Custom Function. The
  function may accept input arguments specified on the schedule.

## Common use cases

- Sync a daily report to an external warehouse via webhook.
- Periodically bulk-close tickets that satisfy criteria a Supervisor Rule
  cannot express.
- Trigger an off-hours health check against an integrated system.

## Limits

Schedules are subject to the org's Custom Function execution limits and
API credit budget. See the API doc's "API Credits" chapter
(`docs/zohodesk/features/18-api.md`).

## Test strategy hooks

- Time-zone correctness: scheduled time is interpreted in the org's
  configured timezone.
- DST transitions: recurring schedules don't double-fire or skip an
  occurrence at a DST boundary.
- Failure handling: when the executed function throws, the failure is
  logged (Audit Log / function logs) and the schedule remains active.
- Disable/enable: pausing a schedule does not lose its next-run state.
