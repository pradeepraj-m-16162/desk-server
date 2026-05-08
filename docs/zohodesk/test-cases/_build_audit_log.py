"""Audit Log test-case builder."""
from __future__ import annotations

import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _common import TC, steps, build  # noqa: E402

DOC = "../features/14-audit-log.md"

PRE_ADMIN = "Admin token; orgId; Enterprise edition (Audit Log feature-gated)."

CASES: list[TC] = []

CASES += [
    TC("Coverage", "Agent CRUD captured",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("Add/edit/deactivate agent; open Audit Log."),
       "All three actions appear with actor, timestamp.", "", "", DOC),
    TC("Coverage", "Role/Profile CRUD captured",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("Create/edit/delete role; open Audit Log."),
       "Entries present.", "", "", DOC),
    TC("Coverage", "Department CRUD captured",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("Add/edit/disable department."), "Entries present.", "", "", DOC),
    TC("Coverage", "Workflow CRUD captured",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("Create/edit/delete workflow."), "Entries present.", "", "", DOC),
    TC("Coverage", "Assignment Rule CRUD captured",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("CRUD AR."), "Entries present.", "", "", DOC),
    TC("Coverage", "SLA CRUD + reorder captured",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("CRUD SLA + reorder."), "Entries present.", "", "", DOC),
    TC("Coverage", "Blueprint CRUD captured",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("CRUD Blueprint."), "Entries present.", "", "", DOC),
    TC("Coverage", "Macro CRUD captured",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("CRUD Macro."), "Entries present.", "", "", DOC),
    TC("Coverage", "Email Template CRUD captured",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("CRUD template."), "Entries present.", "", "", DOC),
    TC("Coverage", "Layout/Field/Picklist changes captured",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("Add field; edit picklist; modify layout."),
       "Entries present.", "", "", DOC),
    TC("Coverage", "Email/IM channel config changes captured",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("Add SupportEmailAddress; modify MailReplyAddress."),
       "Entries present.", "", "", DOC),
    TC("Coverage", "Help Center moderation actions captured",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("Approve/reject community post."), "Entries present.", "", "", DOC),
    TC("Coverage", "OAuth app creation / scope changes captured",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("Create OAuth app at Zoho API console."),
       "Per spec: edition-gated. Verify in Enterprise.", "", "", DOC),
    TC("Coverage", "Per-ticket activity NOT in Audit Log",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("Reply to ticket; check Audit Log."),
       "Ticket activity is in Ticket History, not Audit Log (separation of concerns).",
       "GET /api/v1/tickets/{id}/history", "Desk.tickets.READ", DOC),

    TC("Filter", "Filter by user",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("Audit Log -> filter by Agent A1."),
       "Only A1's actions shown.", "", "", DOC),
    TC("Filter", "Filter by date range",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("Filter last 7 days."), "Only entries in window.", "", "", DOC),
    TC("Filter", "Filter by module",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("Filter module=SLA."), "Only SLA entries.", "", "", DOC),
    TC("Filter", "Filter by action type",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("Filter action=DELETE."), "Only deletions.", "", "", DOC),
    TC("Filter", "Date filter today / month boundary / year boundary",
       "Boundary", "S", "P1", PRE_ADMIN,
       steps("Run filters spanning month/year boundary."),
       "Boundary inclusive per spec; no off-by-one.", "", "", DOC),
    TC("Filter", "Empty result",
       "Positive", "S", "P2", PRE_ADMIN,
       steps("Filter returning no rows."), "Empty-state UI; no errors.", "", "", DOC),

    TC("Tamper", "Existing entry cannot be edited",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("Try API/UI to modify an Audit Log entry."), "Operation not supported / 403.", "", "", DOC),
    TC("Tamper", "Existing entry cannot be deleted",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("Try DELETE on Audit Log entry."), "Operation not supported / 403.", "", "", DOC),
    TC("Tamper", "Bulk delete unavailable",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("Try bulk delete via API."), "404 / 403.", "", "", DOC),

    TC("Export", "Export CSV",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("Export filtered audit log to CSV."),
       "CSV downloads with same fields as UI; timezone preserved.", "", "", DOC),
    TC("Export", "Export PDF",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("Export to PDF."), "PDF downloads.", "", "", DOC),
    TC("Export", "Export of empty filter",
       "Boundary", "S", "P2", PRE_ADMIN,
       steps("Export no-row filter."), "Empty CSV with header / explicit message.", "", "", DOC),
    TC("Export", "Export TZ matches UI",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("Compare UI vs CSV timestamps."), "Match.", "", "", DOC),

    TC("Permission", "Profile w/o 'View Audit Log' cannot access",
       "Negative", "S", "P0", "Custom profile w/o permission.",
       steps("Open Audit Log."), "403 / hidden.", "", "", DOC),
    TC("Permission", "API mirrors UI permission",
       "Negative", "S", "P0", "Custom profile.",
       steps("GET /api/v1/auditLog (or equivalent)."), "401/403.",
       "GET /api/v1/auditLog", "Desk.settings.READ", DOC),
    TC("Profile", "Admin profile sees Audit Log",
       "Positive", "S", "P0", "Admin profile.",
       steps("Open Audit Log."), "Visible.", "", "", DOC),

    TC("Retention", "Entries past retention age roll off",
       "Positive", "L", "P1", PRE_ADMIN,
       steps("Generate entries older than retention; fast-forward."),
       "Entries beyond retention removed.", "", "", DOC),
    TC("Retention", "Edition gate: Standard plan limited retention",
       "Boundary", "S", "P1", PRE_ADMIN,
       steps("Verify retention window matches subscribed edition."),
       "Per documented edition matrix.", "", "", DOC),

    TC("Edge", "i18n actor names rendered",
       "Positive", "S", "P2", PRE_ADMIN,
       steps("Agent name with CJK."), "UI renders correctly.", "", "", DOC),
    TC("Edge", "High volume - 10K entries pagination",
       "Boundary", "L", "P1", PRE_ADMIN,
       steps("Paginate through 10K rows."), "Stable order; no skips/dups.", "", "", DOC),
    TC("Edge", "Concurrent admin actions same second",
       "Positive", "M", "P2", PRE_ADMIN,
       steps("Two admins act in same second."),
       "Both entries present; ordering deterministic.", "", "", DOC),
]


def main() -> int:
    out = pathlib.Path(__file__).resolve().parent
    build("AL", "Audit Log", CASES, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
