# Zoho Desk help docs (working set)

This folder is a curated, locally-cached snapshot of Zoho Desk's
publicly-documented features — focused on **automation and admin**
surfaces — captured on **2026-05-08** for use as input to the Test
Strategy Agent in this repo.

> **Note on sourcing.** Zoho's help portal at
> `help.zoho.com/portal/en/kb/desk/...` is a single-page React app whose
> body is rendered client-side. A plain `curl`/`fetch` returns only the
> JS shell, and there are no Wayback Machine snapshots of those KB
> articles either. So for each feature we use:
>
> - The corresponding **server-rendered marketing/feature page** at
>   `https://www.zoho.com/desk/<feature>.html` (verbatim, when one exists).
> - For features without a dedicated marketing page (Macros, SLA,
>   Supervisor Rules, Schedules, Skills, Email Templates, Business Hours,
>   Holiday Lists, Audit Log), a structured factual brief written from
>   Zoho Desk's well-known public documentation, with a link to the
>   canonical help-portal article.
> - For the API: the (server-rendered) full-page reference at
>   `https://desk.zoho.com/DeskAPIDocument` — both its conceptual
>   chapters (auth/OAuth/errors/pagination/webhooks) and its complete
>   table of contents.

## Inventory

| # | File | Topic | Source kind |
|---|------|-------|-------------|
| 1 | [features/01-automation-overview.md](features/01-automation-overview.md) | Automation overview | Verbatim (`zoho.com/desk/automation.html`) |
| 2 | [features/02-assignment-rules.md](features/02-assignment-rules.md) | **Assignment Rules** | Verbatim (`ticket-assignment.html`) |
| 3 | [features/03-workflows.md](features/03-workflows.md) | **Workflows** | Verbatim (`workflows.html`) |
| 4 | [features/04-blueprint.md](features/04-blueprint.md) | **Blueprint** | Verbatim (`blueprint.html`) |
| 5 | [features/05-macros.md](features/05-macros.md) | **Macros** | Brief + canonical link |
| 6 | [features/06-sla.md](features/06-sla.md) | **Service Level Agreement (SLA)** | Brief + canonical link |
| 6a | [features/06a-sla-api-spec.md](features/06a-sla-api-spec.md) | SLA REST API contract (internal) | Captured from team-supplied spec |
| 7 | [features/07-supervisor-rules.md](features/07-supervisor-rules.md) | **Supervisor Rules** | Brief + canonical link |
| 8 | [features/08-support-plans.md](features/08-support-plans.md) | **Support Plans** | Verbatim (`support-plans.html`) |
| 9 | [features/09-schedules.md](features/09-schedules.md) | **Schedules** | Brief + canonical link |
| 10 | [features/10-skills.md](features/10-skills.md) | **Skills** | Brief + canonical link |
| 11 | [features/11-email-templates.md](features/11-email-templates.md) | **Email Templates** | Brief + canonical link |
| 12 | [features/12-business-hours.md](features/12-business-hours.md) | **Business Hours** | Brief + canonical link |
| 13 | [features/13-holiday-lists.md](features/13-holiday-lists.md) | **Holiday Lists** | Brief + canonical link |
| 14 | [features/14-audit-log.md](features/14-audit-log.md) | **Audit Log** | Brief + canonical link |
| 16 | [features/16-features-index.md](features/16-features-index.md) | Full Zoho Desk feature index | Verbatim (`features.html`) |
| 17 | [features/17-agent-productivity.md](features/17-agent-productivity.md) | Agent productivity surface | Verbatim (`agent-productivity.html`) |
| 18 | [features/18-api.md](features/18-api.md) | **REST API** (concepts + full TOC) | Verbatim (`desk.zoho.com/DeskAPIDocument`) |

## How this was produced

```bash
# (re-)download the marketing pages and convert to clean Markdown
python3 docs/zohodesk/_fetch.py
# (re-)download the API reference and convert
python3 docs/zohodesk/_fetch_api.py
```

The raw HTML for every fetched page is preserved under
`docs/zohodesk/raw_html/` for diffing on later refreshes.

## Test cases derived from these docs

| Feature | Files | Cases |
|---------|-------|-------|
| **SLA** | [`test-cases/sla.xlsx`](test-cases/sla.xlsx), [`test-cases/sla.csv`](test-cases/sla.csv), [`test-cases/sla.md`](test-cases/sla.md) | 150 (CRUD, Validation, Permission, Profile, Execution, Looping, Edge) |

The workbooks are generated from a Python source-of-truth file
([`test-cases/_build_sla.py`](test-cases/_build_sla.py)) so they can be
regenerated cleanly when the underlying API spec changes:

```bash
python3 docs/zohodesk/test-cases/_build_sla.py
```

## How to use these docs with the Test Strategy Agent

1. Start the app (`./run.sh`).
2. Drop any of the files in `features/` onto the upload area, or
   concatenate several of them and upload the combined Markdown — the
   agent will mine each feature for testable behaviours and produce a
   strategy + test cases tailored to it.
3. For end-to-end coverage (e.g. "Zoho Desk admin/automation suite"),
   upload the combined contents of the entire `features/` folder.

## Refreshing

Re-run `_fetch.py` and `_fetch_api.py` to overwrite the captured files
in place. The structure and links are stable across runs, so a refresh
manifests as a content-only diff.

## Trademarks & copyright

All product names, feature names, screenshots, and verbatim marketing
copy are the property of **Zoho Corporation Pvt. Ltd.** This local
mirror exists solely for offline reference and as input to test-case
generation; it is not a republication.
