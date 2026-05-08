# Service Level Agreements (SLA)

- Reference (help portal, JS-rendered): <https://help.zoho.com/portal/en/kb/desk/automation/sla-and-escalation>
- Related marketing context: <https://www.zoho.com/desk/automation.html>, <https://www.zoho.com/desk/features.html>
- Captured: 2026-05-08

> Structured brief; the help-portal article is JS-rendered and cannot be
> scraped. Treat this as a working summary, not verbatim copy.

## What it is

An **SLA** in Zoho Desk is a policy that defines the maximum allowed
**Response Time** and **Resolution Time** for a ticket and the
**escalation actions** that fire when those targets are at risk or breached.
SLAs are evaluated against the organisation's **Business Hours** and
**Holiday Lists**, so weekend/off-hour timers don't inflate breach counts.

## Where it lives

`Setup` -> `Automation` -> `Service Level Agreements`. Per department.

## Key concepts

- **Apply criteria**: which tickets this SLA governs — by priority, channel,
  account, contact, custom field, etc.
- **Targets** (per priority level):
  - **Response time**: time to send the first reply.
  - **Resolution time**: time to mark the ticket Closed.
- **Operational hours**: choose Business Hours set + Holiday List, or run
  the timer on a 24x7 clock.
- **Escalations**: ordered list of *escalation levels* (Level 1, Level 2…)
  each with:
  - **Trigger**: a percentage before due (e.g. 75%), at due time, or N
    minutes/hours after.
  - **Actions**: notify the assignee, notify a manager, update fields,
    re-assign the ticket, run a Custom Function.
- **Default SLA**: a system-provided fallback applied when no other SLA's
  criteria match. Cannot be deleted but can be edited.
- **Contract / Support Plan SLAs**: a Support Plan can carry its own SLA
  that supersedes department SLAs for the linked accounts/contracts.

## Built-in metrics

Tickets carry computed SLA fields exposed in views, reports, and the API:

- `dueDate` (resolution due)
- `responseDueDate`
- `isOverDue` / `isResponseOverdue`
- `slaName`, `slaId`

These appear in the standard **SLA Dashboard** and **SLA reports**.

## Common pitfalls

- Forgetting to assign the SLA's correct **Business Hours**: tickets created
  outside business hours that aren't expected to be worked on still appear
  to "breach" if a 24x7 clock is selected.
- Multiple matching SLAs: only the **first** matching SLA in priority order
  applies — order them deterministically.
- Default SLA on the global department absorbs anything not matched
  elsewhere; ensure its targets are realistic.

## API surface

There is no top-level `/sla` REST resource in the public API; SLA values
appear as derived fields on `Tickets` (`dueDate`, `responseDueDate`,
`isOverDue`, etc.). Account-level SLA association exists:
`List account SLAs`, `Associate or dissociate SLA from account` — see
`docs/zohodesk/features/18-api.md`.

## Test strategy hooks (high level)

- Matrix: priority x channel x account against expected SLA selection.
- Clock arithmetic: response/resolution timers across a Business Hours
  boundary and across a holiday.
- Escalation triggers: fire at exactly the configured threshold, not before
  or after; idempotent under retries.
- Pause/Resume on `On Hold` status (configurable in Time Tracking settings).
- API consumers: assert ticket payloads expose the SLA fields documented
  above with the expected types/timezones.
