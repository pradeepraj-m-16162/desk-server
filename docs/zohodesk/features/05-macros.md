# Macros

- Reference (help portal, JS-rendered): <https://help.zoho.com/portal/en/kb/desk/automation/macros>
- Related marketing context: <https://www.zoho.com/desk/automation.html>, <https://www.zoho.com/desk/agent-productivity.html>
- Captured: 2026-05-08

> This file is a structured feature brief written from Zoho Desk's public
> documentation. The canonical help-portal page above is rendered via
> JavaScript and cannot be fetched as static HTML, so the text below is a
> distilled summary intended for downstream test-strategy generation. Open
> the URL above for the full, current article.

## What it is

A **Macro** is a *manually triggered* set of actions that an agent applies
to one or more tickets on demand. Where Workflows and Assignment Rules run
automatically when criteria match, Macros require an agent's click — making
them the right tool for situational, judgement-driven actions ("close this
spam ticket, reply with template X, tag it `spam`, and assign it to QA").

## Where it lives in the product

`Setup` -> `Automation` -> `Macros`. Created per-department and applied from
the ticket detail view via the `Apply Macro` button (or the bulk-action menu
on a ticket list).

## Key concepts

- **Criteria (optional)**: filter which tickets the macro is offered for.
- **Actions**: any combination of:
  - Update field values (status, priority, classification, custom fields)
  - Send an email reply using an Email Template
  - Add a comment (public or private)
  - Add tags
  - Assign to an agent or team
  - Run a Custom Function (Deluge)
- **Sequencing**: actions execute in the order listed inside the macro.
- **Permissions**: governed by the agent's profile permission `Manage
  Macros` and per-action permissions (e.g. ability to reply on a ticket).

## Common use cases

- Apply a standard "first-response acknowledgement" reply.
- Mark a ticket as spam, set status `Closed`, and tag it.
- Triage: change classification, set priority, route to a team.
- Bulk-apply identical actions to several selected tickets.

## How it differs from Workflow / Blueprint

| Mechanism      | Trigger                | Best for                              |
|----------------|------------------------|---------------------------------------|
| Workflow Rule  | Auto on event/criteria | Standardised, always-on automations   |
| Assignment Rule| Auto on ticket arrival | Routing tickets to agents/teams       |
| Blueprint      | Auto, state-machine    | Multi-step, multi-team processes      |
| Macro          | **Manual** (agent)     | One-off, judgement-driven action sets |

## API surface

The Zoho Desk REST API does not expose Macros as a first-class CRUD module
— Macros are configured through the UI. (See `docs/zohodesk/features/18-api.md`
for everything that *is* available via the API: EmailTemplates, Blueprints,
Tickets, etc.)

## Test strategy hooks (high level)

- Permission matrix: ensure agents without `Manage Macros` cannot create
  / edit macros, but can apply allowed ones.
- Criteria evaluation: confirm only matching tickets surface the macro.
- Action ordering: assert side-effects occur in declared order, and that a
  failing action (e.g. reply with broken template) does not silently skip
  subsequent actions.
- Bulk apply: integrity of partial-success handling across multiple tickets.
- Audit Log: verify macro execution is recorded with the executing agent.
