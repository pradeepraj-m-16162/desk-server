"""Schedules test-case builder."""
from __future__ import annotations

import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _common import TC, steps, build  # noqa: E402

DOC = "../features/09-schedules.md"

PRE_ADMIN = "Admin token; orgId set; a Custom Function 'CF_DailyReport' exists; org timezone configured."

CASES: list[TC] = []

CASES += [
    TC("CRUD-Create", "Create one-time schedule",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("POST /schedules type=ONE_TIME, runAt=<future ISO>, functionId=CF_DailyReport."),
       "201; schedule appears with status=PENDING.",
       "POST /api/v1/schedules", "Desk.automations.CREATE", DOC),
    TC("CRUD-Create", "Create recurring schedule (daily)",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("POST type=RECURRING, cron=0 9 * * *, functionId=CF_DailyReport."),
       "201; next-run displayed.",
       "POST /api/v1/schedules", "Desk.automations.CREATE", DOC),
    TC("CRUD-Create", "runAt in the past",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("POST one-time with runAt yesterday."), "400 INVALID_DATA.",
       "POST /api/v1/schedules", "Desk.automations.CREATE", DOC),
    TC("CRUD-Create", "Bad cron",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("POST cron='abc'."), "400.",
       "POST /api/v1/schedules", "Desk.automations.CREATE", DOC),
    TC("CRUD-Create", "Function not found",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("POST with functionId=999."), "400 / 404.",
       "POST /api/v1/schedules", "Desk.automations.CREATE", DOC),
    TC("CRUD-Read", "Get schedule",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("GET /api/v1/schedules/{id}."), "200 with next-run, status.",
       "GET /api/v1/schedules/{id}", "Desk.automations.READ", DOC),
    TC("CRUD-Read", "List schedules",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("GET /api/v1/schedules."), "200 list.",
       "GET /api/v1/schedules", "Desk.automations.READ", DOC),
    TC("CRUD-Update", "PATCH cadence",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("PATCH cron='0 10 * * *'."), "200; next-run reflects.",
       "PATCH /api/v1/schedules/{id}", "Desk.automations.UPDATE", DOC),
    TC("CRUD-Update", "Pause/resume schedule",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("PATCH isActive=false; observe; PATCH back true."),
       "Paused: no fires. Resumed: fires from next cron tick.",
       "PATCH /api/v1/schedules/{id}", "Desk.automations.UPDATE", DOC),
    TC("CRUD-Delete", "Delete schedule",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("DELETE /api/v1/schedules/{id}."), "204; pending fire cancelled.",
       "DELETE /api/v1/schedules/{id}", "Desk.automations.DELETE", DOC),

    TC("Execution", "One-time fires once at runAt",
       "Positive", "M", "P0", PRE_ADMIN,
       steps("Wait for runAt."), "Function executes once; status=COMPLETED.", "", "", DOC),
    TC("Execution", "Recurring fires at every cron tick",
       "Positive", "M", "P0", PRE_ADMIN,
       steps("Run for 3 ticks."), "Function executes 3 times; logs preserved per run.", "", "", DOC),
    TC("Execution", "DST forward - no double fire",
       "Boundary", "L", "P1", PRE_ADMIN,
       steps("Cron at 02:30 in DST timezone; spring-forward day."),
       "Per spec: skip or shift; not double fire.", "", "", DOC),
    TC("Execution", "DST backward - no missed fire",
       "Boundary", "L", "P1", PRE_ADMIN,
       steps("Same cron; fall-back day."), "Per spec: single fire, not duplicated.", "", "", DOC),
    TC("Execution", "Function throws - schedule remains active",
       "Negative", "M", "P1", PRE_ADMIN,
       steps("CF raises; let next tick run."),
       "Failure logged; schedule not auto-disabled; next tick still fires.", "", "", DOC),
    TC("Execution", "Function long-running over next tick",
       "Negative", "M", "P1", PRE_ADMIN,
       steps("Run a CF longer than the cron interval."),
       "Either skipped or queued per spec; no overlap if not allowed.", "", "", DOC),
    TC("Execution", "Pause cancels in-flight pending fire",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("Pause schedule between schedule create and runAt."),
       "Pending fire skipped.", "", "", DOC),
    TC("Execution", "Schedule -> WF listens (TC-035)",
       "Positive", "M", "P1", PRE_ADMIN,
       steps("Mirror TC-035: Schedule action (non-CF) fires; WF listens."),
       "Per existing matrix: WF does NOT execute (status TBD).", "", "", DOC),
    TC("Execution", "Schedule consumes API credits per call",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("Run schedule; check API credit dashboard."),
       "Credits decremented per CF execution.", "", "", DOC),

    TC("Permission", "POST without CREATE scope",
       "Negative", "S", "P0", "Token READ.",
       steps("POST /schedules."), "401/403.",
       "POST /api/v1/schedules", "Desk.automations.READ", DOC),
    TC("Permission", "Light Agent cannot create",
       "Negative", "S", "P1", "Light Agent.",
       steps("POST."), "403.",
       "POST /api/v1/schedules", "Desk.automations.CREATE", DOC),
    TC("Profile", "Admin UI CRUD",
       "Positive", "S", "P0", "Admin profile.",
       steps("Developer Space -> Schedules; CRUD."), "Succeeds.", "", "", DOC),
    TC("Profile", "Custom profile w/o developer space access",
       "Negative", "S", "P1", "Custom profile.",
       steps("Open Schedules."), "Hidden.", "", "", DOC),
    TC("Validation", "Required: type",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("POST without type."), "400.",
       "POST /api/v1/schedules", "Desk.automations.CREATE", DOC),
    TC("Validation", "type=ONE_TIME requires runAt",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("POST one-time without runAt."), "400.",
       "POST /api/v1/schedules", "Desk.automations.CREATE", DOC),
    TC("Validation", "type=RECURRING requires cron",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("POST recurring without cron."), "400.",
       "POST /api/v1/schedules", "Desk.automations.CREATE", DOC),
    TC("Edge", "100 schedules at once",
       "Boundary", "L", "P2", PRE_ADMIN,
       steps("Create 100 distinct schedules."),
       "All registered; engine workload manageable.",
       "POST /api/v1/schedules", "Desk.automations.CREATE", DOC),
    TC("Edge", "Audit log captures CRUD + executions",
       "Positive", "S", "P0", "Admin profile.",
       steps("Run CRUD + a few executions; check audit log."),
       "All present with timing.", "", "", DOC),
    TC("Edge", "i18n schedule name",
       "Positive", "S", "P2", PRE_ADMIN,
       steps("Name='毎日レポート'."), "Round-trip OK.",
       "POST /api/v1/schedules", "Desk.automations.CREATE", DOC),
]


def main() -> int:
    out = pathlib.Path(__file__).resolve().parent
    build("SCH", "Schedules", CASES, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
