# Skills

- Reference (help portal, JS-rendered): <https://help.zoho.com/portal/en/kb/desk/automation/skill-based-ticket-assignment>
- Related marketing context: <https://www.zoho.com/desk/ticket-assignment.html>
- Captured: 2026-05-08

> Structured brief; the help-portal article is JS-rendered.

## What it is

**Skills** in Zoho Desk model the competencies an agent has (e.g. "Spanish",
"Tier-2 Billing", "iOS troubleshooting"). They drive **skill-based
ticket assignment**: an Assignment Rule can route a ticket to the agent
whose skill set best matches criteria computed from the ticket's contents.

## Concepts

- **Skill Type** (taxonomy): a category of competence (e.g. *Language*,
  *Product*).
- **Skill** (instance under a type): the concrete value (e.g. *Spanish*).
- **Skill Configuration**: the ticket-side criteria mapping — "if a
  ticket's `Subject` contains French keywords or its `language` field is
  `fr`, then the required skill is *French*".
- **Agent skill mapping**: each agent is associated with the skills they
  hold.
- **Routing Preference**: the round-robin / load-balanced algorithm that
  picks an agent among those who hold the required skills.

## Where it lives

`Setup` -> `General` -> `Skills` for the taxonomy + agent mapping;
`Setup` -> `Automation` -> `Assignment Rules` to use Skills as the routing
strategy.

## API surface (selected)

The Zoho Desk API exposes skills as a first-class resource — see
`docs/zohodesk/features/18-api.md` for the full TOC. Highlights:

- `Create Skill Type`, `View Skill Type`, `Update / Delete / List Skill Types`
- `Create / View / Update / Delete / List Skills`
- `Reorder Skills in a Department`
- `Get Skills of an Agent`, `Map Skills in a Department with an Agent`
- `Get Criteria Fields for Skill in a Department`
- `Get / Update Skill Configuration`
- On `Tickets`: `Execute Skill Based Assignment`, `Recalculate Skills`
- On `Agents` / `agentAvailability`: configure online/offline status that
  feeds skill-based routing.

## Test strategy hooks

- Resolution priority: when multiple skills match a ticket, the
  configured priority order is honored.
- Empty match: ticket falls back to the regular Assignment Rule when no
  agent with the required skill is available.
- Recalculation: after a ticket update changes its derived skills, the
  assignment is updated as configured (manual / automatic).
- Permission boundary: an agent without skill-mapping permission cannot
  modify their own skill set.
