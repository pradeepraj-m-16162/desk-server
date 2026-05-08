"""Supervisor Rules test-case builder."""
from __future__ import annotations

import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _common import TC, steps, build  # noqa: E402

DOC = "../features/07-supervisor-rules.md"

PRE_ADMIN = "Admin OAuth token; orgId set; dept exists; agents A1,A2; one Email Template; Business Hours configured."
PRE_TKT = "Tickets matching the supervisor criteria exist; the rule's schedule has at least one tick available."

CASES: list[TC] = []

# CRUD ----------------------------------------------------------------------
CASES += [
    TC("CRUD-Create", "Create supervisor rule - happy path",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("POST supervisor rule with criteria 'status=Open AND age>=2h', schedule=hourly, action=notify A1."),
       "201; rule active; first scan scheduled.",
       "POST /api/v1/supervisorRules", "Desk.automations.CREATE", DOC),
    TC("CRUD-Create", "Time-based criteria - 'modifiedTime older than X'",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("POST rule criteria 'modifiedTime older than 7 days'."), "Created.",
       "POST /api/v1/supervisorRules", "Desk.automations.CREATE", DOC),
    TC("CRUD-Create", "Rule without time-based criteria",
       "Negative", "S", "P1", PRE_ADMIN,
       steps("POST rule with only 'priority=High'."),
       "400 INVALID_DATA: at least one time-based criterion required.",
       "POST /api/v1/supervisorRules", "Desk.automations.CREATE", DOC),
    TC("CRUD-Create", "Rule with no actions",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("POST rule with actions=[]."), "400 INVALID_DATA.",
       "POST /api/v1/supervisorRules", "Desk.automations.CREATE", DOC),
    TC("CRUD-Create", "Schedule cadence - hourly / daily / weekly",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("POST 3 rules with each cadence."), "All created.",
       "POST /api/v1/supervisorRules", "Desk.automations.CREATE", DOC),
    TC("CRUD-Create", "Cadence shorter than min allowed",
       "Negative", "S", "P1", PRE_ADMIN,
       steps("POST rule with cadence=1 minute."),
       "400 INVALID_DATA: minimum cadence per spec.",
       "POST /api/v1/supervisorRules", "Desk.automations.CREATE", DOC),
    TC("CRUD-Read", "Get supervisor rule",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("GET /api/v1/supervisorRules/{id}."), "200.",
       "GET /api/v1/supervisorRules/{id}", "Desk.automations.READ", DOC),
    TC("CRUD-Read", "List rules",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("GET /api/v1/supervisorRules?departmentId=X."), "200.",
       "GET /api/v1/supervisorRules", "Desk.automations.READ", DOC),
    TC("CRUD-Update", "PATCH cadence",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("PATCH cadence from hourly to daily."), "200; next-run rescheduled.",
       "PATCH /api/v1/supervisorRules/{id}", "Desk.automations.UPDATE", DOC),
    TC("CRUD-Update", "Toggle isActive",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("PATCH isActive=false; observe scheduled scans."),
       "Inactive rule does not run; schedule preserved.",
       "PATCH /api/v1/supervisorRules/{id}", "Desk.automations.UPDATE", DOC),
    TC("CRUD-Delete", "Delete rule",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("DELETE /api/v1/supervisorRules/{id}."), "204.",
       "DELETE /api/v1/supervisorRules/{id}", "Desk.automations.DELETE", DOC),
]

# Execution ----------------------------------------------------------------
CASES += [
    TC("Execution", "Rule fires on schedule and matches expected tickets",
       "Positive", "M", "P0", PRE_TKT,
       steps("Wait for scheduled tick.", "Inspect activity logs for matched tickets."),
       "Configured action applied to all matching tickets.",
       "", "", DOC),
    TC("Execution", "Idempotency: rule does not refire on already-actioned ticket",
       "Positive", "M", "P0", PRE_TKT,
       steps("Action sets a flag 'escalated=true'; next scan."),
       "Tickets with flag=true are excluded; no duplicate fire.", "", "", DOC),
    TC("Execution", "Rule refires when criteria still true and no flag",
       "Negative", "M", "P0", PRE_TKT,
       steps("Action does not flag the ticket; let two scans run."),
       "Ticket actioned twice; over-notification reported.", "", "", DOC),
    TC("Execution", "Rule respects Business Hours timer",
       "Positive", "L", "P0", PRE_TKT,
       steps("Criteria 'open >2h' against BH; ticket spans weekend."),
       "Only counts business hours; rule does not fire at start of Saturday.", "", "", DOC),
    TC("Execution", "Re-assign action - target agent inactive",
       "Negative", "S", "P1", PRE_TKT,
       steps("Configure re-assign to A1; deactivate A1; let scan run."),
       "Action skipped with audit entry; rule does not crash.", "", "", DOC),
    TC("Execution", "Send Email action - template missing",
       "Negative", "S", "P1", PRE_TKT,
       steps("Delete the template after rule creation; let scan run."),
       "Rule logs warning, skips that ticket's email step; other actions still execute.", "", "", DOC),
    TC("Execution", "CF action - hop limit",
       "Boundary", "M", "P1", PRE_TKT,
       steps("CF triggered by Supervisor calls another CF (hop=2)."),
       "Hop limit per portal honored (TC-022/TC-023).",
       "", "", DOC),
    TC("Execution", "Volume scan: 1000 tickets matched",
       "Boundary", "L", "P1", PRE_TKT,
       steps("Pre-load 1000 matching tickets; let scan run."),
       "All actioned within reasonable time; no throttling errors.", "", "", DOC),
    TC("Execution", "Concurrency: rule scan vs WF mutating same field",
       "Negative", "L", "P1", PRE_TKT,
       steps("Workflow updates a field same time as Supervisor."),
       "Last-writer-wins; no partial corruption; ticket activity history preserves both.",
       "", "", DOC),
]

# Looping ------------------------------------------------------------------
CASES += [
    TC("Looping", "Supervisor field update -> WF EDIT does NOT fire (TC-032)",
       "Positive", "M", "P1", PRE_TKT,
       steps("Mirror TC-032."), "WF does NOT fire.", "", "", DOC),
    TC("Looping", "Supervisor escalation -> SLA criteria field changed",
       "Positive", "M", "P0", PRE_TKT,
       steps("Supervisor sets priority=High; SLA criteria includes priority."),
       "SLA re-evaluates if executeOn.events includes EDIT.",
       "", "", DOC),
    TC("Looping", "Supervisor moves ticket to Dept B",
       "Positive", "L", "P1", PRE_TKT,
       steps("Action: move ticket to dept B."),
       "Dept B CREATE-event WFs and SLA bind; Direct Assignment in B skipped (mirror TC-028/TC-029).", "", "", DOC),
    TC("Looping", "Supervisor + SLA both target same ticket",
       "Negative", "M", "P1", PRE_TKT,
       steps("Supervisor and SLA both notify the assignee at similar times."),
       "Two emails sent; not deduplicated (each engine independent). Document if dedup needed.",
       "", "", DOC),
]

# Permission / Profile / Validation / Edge ---------------------------------
CASES += [
    TC("Permission", "POST without CREATE scope",
       "Negative", "S", "P0", "Token READ only.",
       steps("POST."), "401/403.",
       "POST /api/v1/supervisorRules", "Desk.automations.READ", DOC),
    TC("Permission", "PATCH without UPDATE scope",
       "Negative", "S", "P0", "Token READ.",
       steps("PATCH."), "401/403.",
       "PATCH /api/v1/supervisorRules/{id}", "Desk.automations.READ", DOC),
    TC("Permission", "DELETE without DELETE scope",
       "Negative", "S", "P0", "Token UPDATE.",
       steps("DELETE."), "401/403.",
       "DELETE /api/v1/supervisorRules/{id}", "Desk.automations.UPDATE", DOC),
    TC("Permission", "Cross-tenant access",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("Auth Org A; GET id from Org B."), "404.",
       "GET /api/v1/supervisorRules/{id}", "Desk.automations.READ", DOC),
    TC("Profile", "Admin UI CRUD",
       "Positive", "S", "P0", "Admin profile.",
       steps("Setup -> Automation -> Supervise; create/edit/delete."), "Succeeds.", "", "", DOC),
    TC("Profile", "Custom profile w/o 'Manage Automation'",
       "Negative", "S", "P1", "Custom profile.",
       steps("Open Supervise."), "Hidden/read-only.", "", "", DOC),
    TC("Validation", "Required: criteria",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("POST with no criteria."), "400.",
       "POST /api/v1/supervisorRules", "Desk.automations.CREATE", DOC),
    TC("Validation", "Required: schedule",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("POST with no schedule."), "400.",
       "POST /api/v1/supervisorRules", "Desk.automations.CREATE", DOC),
    TC("Validation", "schedule.cadence enum",
       "Negative", "S", "P1", PRE_ADMIN,
       steps("POST cadence='ANNUAL'."), "400 INVALID_DATA.",
       "POST /api/v1/supervisorRules", "Desk.automations.CREATE", DOC),
    TC("Edge", "Mass disable: deactivating dept-level escalations stops scans",
       "Positive", "M", "P1", PRE_ADMIN,
       steps("Toggle Supervisor escalation status off for dept (if supported)."),
       "All scans paused.", "", "", DOC),
    TC("Edge", "Audit log",
       "Positive", "S", "P0", "Admin profile.",
       steps("CRUD; check audit log."), "Entries present.", "", "", DOC),
    TC("Edge", "i18n rule name CJK",
       "Positive", "S", "P2", PRE_ADMIN,
       steps("Name='監視ルール 24時間'."), "Round-trip OK.",
       "POST /api/v1/supervisorRules", "Desk.automations.CREATE", DOC),
]


def main() -> int:
    out = pathlib.Path(__file__).resolve().parent
    build("SUP", "Supervisor Rules", CASES, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
