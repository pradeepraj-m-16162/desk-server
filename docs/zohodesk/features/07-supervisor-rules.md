# Supervisor Rules

- Reference (help portal, JS-rendered): <https://help.zoho.com/portal/en/kb/desk/automation/supervise>
- Related marketing context: <https://www.zoho.com/desk/automation.html>
- Captured: 2026-05-08

> Structured brief; the help-portal article is JS-rendered.

## What it is

A **Supervisor Rule** is a *time-based* automation that periodically scans
existing tickets and fires actions on tickets that have been sitting in a
particular state for too long. Where Workflows fire on a discrete event
(create / update), Supervisor Rules fire because **time has passed** without
the desired event happening.

Typical examples:

- "Notify the manager if a ticket has been `Open` and unresponded for >2h."
- "Auto-close tickets that have stayed in `Customer Replied = no` for 7
  days after the last agent reply."
- "Re-assign tickets sitting on a vacationing agent's queue."

## Where it lives

`Setup` -> `Automation` -> `Supervise`.

## Anatomy of a rule

- **Schedule**: how often the engine evaluates the rule (e.g. every hour).
- **Criteria**: which tickets are scanned (status, age, owner, custom
  fields, last-activity time, etc.).
- **Time-based criteria** is the distinguishing feature — usually:
  - "Created time is more than X hours ago"
  - "Modified time is older than Y days"
  - "Status has been `Open` for more than Z hours"
- **Actions**: notify, update fields, assign, run Custom Function — same
  palette as Workflows.

## Differences from Workflows

| Feature              | Workflow Rule        | Supervisor Rule           |
|----------------------|----------------------|---------------------------|
| Trigger              | Event (CRUD)         | Time (scheduled scan)     |
| Re-runs over a ticket| No (one-shot)        | Yes (until criteria fail) |
| Best for             | "On X happen Y"      | "If X *hasn't* happened"  |

## Common pitfalls

- Rules with broad criteria + frequent schedule + heavy actions can throw
  off API credit consumption. Throttle the schedule.
- A rule can re-fire on the same ticket if the criteria stays true. Use a
  field update (e.g. set `escalated = true`) as part of the action so the
  next evaluation excludes the ticket.

## API surface

Supervisor Rules are not a first-class CRUD resource in the public API —
they are configured in the UI. Their effects (field updates, assignments,
notifications) are visible through the regular Tickets / Notification API
endpoints.

## Test strategy hooks

- Scheduling: rule fires on the configured cadence and not in between.
- Idempotency: re-running over an already-actioned ticket does not double
  up notifications/assignments unless that's intended.
- Time math: respects the same Business Hours / Holiday List choice as
  related SLAs (so "open >2h" doesn't misfire over a weekend).
- Concurrency: a ticket touched by both a Workflow and a Supervisor Rule
  ends in a deterministic state.
