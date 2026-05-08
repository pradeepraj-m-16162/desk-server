# Email Templates

- Reference (help portal, JS-rendered): <https://help.zoho.com/portal/en/kb/desk/customization/email-templates>
- Related marketing context: <https://www.zoho.com/desk/agent-productivity.html>
- Captured: 2026-05-08

> Structured brief; the help-portal article is JS-rendered.

## What it is

An **Email Template** is a reusable message body (subject + HTML/plain
text) with **placeholders** (merge fields) that resolve at send time
against a ticket / contact / account context. Email Templates are the
unit consumed by:

- Manual agent replies (template picker in the reply composer)
- Workflow Rule "Send email" actions
- Supervisor Rule notifications
- Macros that include a "Send email" action
- Notification Rules (status change, ticket received, etc.)
- Customer survey/CSAT mailers

## Where it lives

`Setup` -> `Customization` -> `Email Templates`. Templates can be
organized into **Template Folders** for shared/private scoping.

## Concepts

- **Folder** -> public / private visibility, ownership, sharing.
- **Subject** + **HTML body** with placeholder syntax
  `${Tickets.fieldName}`, `${Contacts.firstName}`, etc.
- **Attachments** — static files cloned with each send.
- **Multiple languages**: separate templates per locale; the active one
  is picked by the recipient's language or workflow logic.
- **Cloning** — the API supports cloning templates and their attachments.

## API surface

First-class CRUD plus folder management — see
`docs/zohodesk/features/18-api.md`. Endpoints include:

- `Add Template`, `View Template`, `Update Template`, `Delete Template`,
  `Listing Templates`
- `Rendering a Template` (resolve placeholders against a sample ticket)
- `Fetching placeholders`
- `Cloning a Email Template Attachments`
- `TemplateFolders`: add / get / update / delete / list

## Test strategy hooks

- Placeholder resolution: each documented placeholder resolves correctly
  for tickets, contacts, accounts, and custom fields.
- Missing data fallback: undefined / null fields render as empty (or the
  template's configured default), never the raw `${...}` token.
- Cross-locale: rendering with the recipient's locale picks the correct
  language template.
- Sanitisation: HTML body is sanitised against XSS when an end-user-controlled
  field is interpolated into agent-facing previews.
- Attachments: attachment cloning preserves filename + content-type +
  size and works under storage-quota edge cases.
