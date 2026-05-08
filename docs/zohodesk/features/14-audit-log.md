# Audit Log

- Reference (help portal, JS-rendered): <https://help.zoho.com/portal/en/kb/desk/general-settings/articles/audit-log>
- Captured: 2026-05-08

> Structured brief; the help-portal article is JS-rendered.

## What it is

The **Audit Log** is the org-wide, append-only record of administrative
and configuration-changing actions performed in Zoho Desk. It is the
primary forensic surface for answering "who changed what, when?".

## What it captures (typical scope)

- User & role mutations (create / update / delete / activate / deactivate
  agents; role and profile edits)
- Department configuration changes (creation, deletion, re-association)
- Automation changes (creating / editing / deleting Workflows,
  Assignment Rules, Blueprints, Macros, Supervisor Rules, Schedules, SLAs)
- Layout / Field / Picklist changes
- Channel & email configuration changes (mail reply addresses, support
  email addresses, IM channels)
- Help Center / community moderation actions
- Security-relevant events (login attempts at the org level, OAuth app
  creation, scope changes) — depending on edition

The Audit Log captures **configuration & admin** events. Per-ticket
activity (status changes, replies) is captured separately under each
ticket's **Activity History** / `Get ticket history` API.

## Where it lives

`Setup` -> `Data Administration` -> `Audit Log`. Filterable by user,
date range, module, and action type. Edition-gated: full access typically
requires the Enterprise plan.

## Retention

Retention is plan-dependent (commonly 6 months on standard editions, up
to 2+ years on higher editions). Old entries roll off when the limit is
reached. For long-term storage, periodically export.

## Test strategy hooks

- Coverage: every administrative API/UI action that modifies config
  appears in the Audit Log within a small bounded delay.
- Tamper-resistance: existing entries cannot be edited or deleted by
  any role.
- Filtering: by user, action type, date range — including edge cases
  (today's entries, entries spanning month/year boundary).
- Export: CSV/PDF export contains the same fields shown in the UI and
  preserves timezone formatting.
- Permission boundary: only profiles with `View Audit Log` permission
  can see the page; the API mirrors this restriction.
