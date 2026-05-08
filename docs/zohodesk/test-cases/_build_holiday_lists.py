"""Holiday Lists test-case builder."""
from __future__ import annotations

import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _common import TC, steps, build  # noqa: E402

DOC = "../features/13-holiday-lists.md"
DOC_API = "../features/18-api.md"

PRE_ADMIN = "Admin token; orgId; dept; one BH set referencing the list."

CASES: list[TC] = []

CASES += [
    TC("CRUD-Create", "Create holiday list",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("POST /api/v1/holidayLists name='IN-Holidays' year=2026."),
       "201.", "POST /api/v1/holidayLists", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Create", "Add multiple holiday entries",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("POST list with entries [Republic Day, Independence Day, Christmas]."),
       "All persisted.", "POST /api/v1/holidayLists", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Create", "Duplicate name",
       "Negative", "S", "P1", PRE_ADMIN,
       steps("POST duplicate."), "400 DUPLICATE_DATA.",
       "POST /api/v1/holidayLists", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Create", "Duplicate date in same list",
       "Negative", "S", "P1", PRE_ADMIN,
       steps("Two entries with same date in one list."),
       "400 INVALID_DATA / silently merged. Document.",
       "POST /api/v1/holidayLists", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Create", "Date in past",
       "Boundary", "S", "P2", PRE_ADMIN,
       steps("Add 2020-01-01."),
       "Per spec: accepted (historical) or rejected. Document.",
       "POST /api/v1/holidayLists", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Read", "Get list",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("GET /api/v1/holidayLists/{id}."), "200.",
       "GET /api/v1/holidayLists/{id}", "Desk.settings.READ", DOC_API),
    TC("CRUD-Read", "List all holiday lists",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("GET /api/v1/holidayLists."), "200.",
       "GET /api/v1/holidayLists", "Desk.settings.READ", DOC_API),
    TC("CRUD-Update", "Add entry to existing list",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("PATCH list adding a new date."), "200.",
       "PATCH /api/v1/holidayLists/{id}", "Desk.settings.UPDATE", DOC_API),
    TC("CRUD-Update", "Remove entry",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("PATCH list removing date X."), "200; SLA timers using X re-eval per spec.",
       "PATCH /api/v1/holidayLists/{id}", "Desk.settings.UPDATE", DOC_API),
    TC("CRUD-Delete", "Delete list in use",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("DELETE list referenced by BH."), "409 IN_USE.",
       "DELETE /api/v1/holidayLists/{id}", "Desk.settings.DELETE", DOC_API),
    TC("CRUD-Delete", "Delete list not in use",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("Detach from BH; DELETE."), "204.",
       "DELETE /api/v1/holidayLists/{id}", "Desk.settings.DELETE", DOC_API),

    TC("Execution", "SLA dueDate skips holiday",
       "Positive", "L", "P0", PRE_ADMIN,
       steps("Create ticket whose dueDate would land on a holiday."),
       "dueDate shifted to next working day.", "", "", DOC),
    TC("Execution", "Multi-holiday cluster (consecutive)",
       "Positive", "L", "P0", PRE_ADMIN,
       steps("Add 3 consecutive holidays; create ticket spanning them."),
       "dueDate skips all three.", "", "", DOC),
    TC("Execution", "Holiday overlapping a weekend",
       "Boundary", "S", "P1", PRE_ADMIN,
       steps("Add Saturday holiday for Mon-Fri BH."),
       "No double subtraction (Saturday already non-working).", "", "", DOC),
    TC("Execution", "Editing list in active use",
       "Positive", "M", "P1", PRE_ADMIN,
       steps("Add holiday between createdTime and dueDate of in-flight ticket."),
       "dueDate recomputed on next eval (or frozen) per spec. Document.",
       "PATCH /api/v1/holidayLists/{id}", "Desk.settings.UPDATE", DOC),

    TC("Permission", "POST without CREATE scope",
       "Negative", "S", "P0", "Token READ.",
       steps("POST /holidayLists."), "401/403.",
       "POST /api/v1/holidayLists", "Desk.settings.READ", DOC_API),
    TC("Permission", "Cross-tenant id",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("Auth Org A access list Org B."), "404.",
       "GET /api/v1/holidayLists/{id}", "Desk.settings.READ", DOC_API),
    TC("Profile", "Admin UI CRUD",
       "Positive", "S", "P0", "Admin profile.",
       steps("Setup -> General -> Holidays; CRUD."), "Succeeds.", "", "", DOC),
    TC("Profile", "Custom profile w/o 'Manage Holidays'",
       "Negative", "S", "P1", "Custom profile.",
       steps("Open Holidays setup."), "Read-only.", "", "", DOC),

    TC("Validation", "Empty entries[]",
       "Boundary", "S", "P2", PRE_ADMIN,
       steps("POST with entries=[]."), "Per spec: allowed (empty list) or rejected.",
       "POST /api/v1/holidayLists", "Desk.settings.CREATE", DOC_API),
    TC("Validation", "Invalid date format",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("Date='25/12/2026' instead of ISO."), "400.",
       "POST /api/v1/holidayLists", "Desk.settings.CREATE", DOC_API),
    TC("Validation", "Date entry without name",
       "Negative", "S", "P1", PRE_ADMIN,
       steps("Entry with no description."), "Per spec: allowed or rejected. Document.",
       "POST /api/v1/holidayLists", "Desk.settings.CREATE", DOC_API),
    TC("Edge", "Audit log captures Holiday mutations",
       "Positive", "S", "P0", "Admin.",
       steps("CRUD; check audit log."), "All present.", "", "", DOC),
    TC("Edge", "i18n holiday names",
       "Positive", "S", "P2", PRE_ADMIN,
       steps("Entries with Hindi/Japanese names."),
       "Round-trip OK.", "POST /api/v1/holidayLists", "Desk.settings.CREATE", DOC_API),
    TC("Edge", "Year rollover - need next year's list",
       "Positive", "M", "P1", PRE_ADMIN,
       steps("Have only 2026 entries; on Dec 31 2026, create ticket landing in 2027."),
       "If no 2027 entries, no holidays subtracted in 2027 (admin must add them).",
       "", "", DOC),
    TC("Edge", "Bulk import 100 holidays",
       "Boundary", "M", "P2", PRE_ADMIN,
       steps("POST list with 100 entries."), "Persisted.",
       "POST /api/v1/holidayLists", "Desk.settings.CREATE", DOC_API),
]


def main() -> int:
    out = pathlib.Path(__file__).resolve().parent
    build("HL", "Holiday Lists", CASES, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
