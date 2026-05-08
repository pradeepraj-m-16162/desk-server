"""Support Plans test-case builder."""
from __future__ import annotations

import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _common import TC, steps, build  # noqa: E402

DOC = "../features/08-support-plans.md"
DOC_API = "../features/18-api.md"

PRE_ADMIN = "Admin token; orgId set; dept exists; Account A1 exists; SLA 'Premium' configured; agent A1."

CASES: list[TC] = []

# CRUD
CASES += [
    TC("CRUD-Create", "Create support plan with billing details",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("POST /api/v1/supportPlans with name, type=PrePaid, billingCycle=Monthly, slaId=Premium."),
       "201; visible under Setup.",
       "POST /api/v1/supportPlans", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Create", "Plan type=PostPaid",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("POST plan type=PostPaid with hourly rate."), "Created.",
       "POST /api/v1/supportPlans", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Create", "Plan with no SLA reference",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("POST plan without slaId."), "Created; ticket falls back to dept SLA on bound accounts.",
       "POST /api/v1/supportPlans", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Create", "Plan SLA cross-dept",
       "Negative", "S", "P1", PRE_ADMIN,
       steps("POST plan slaId from dept B in dept A plan."), "400 INVALID_DATA.",
       "POST /api/v1/supportPlans", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Create", "Duplicate plan name",
       "Negative", "S", "P1", PRE_ADMIN,
       steps("POST duplicate."), "400 DUPLICATE_DATA.",
       "POST /api/v1/supportPlans", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Read", "Get support plan",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("GET /api/v1/supportPlans/{id}."), "200.",
       "GET /api/v1/supportPlans/{id}", "Desk.settings.READ", DOC_API),
    TC("CRUD-Read", "List support plans",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("GET /api/v1/supportPlans."), "200 list.",
       "GET /api/v1/supportPlans", "Desk.settings.READ", DOC_API),
    TC("CRUD-Update", "PATCH plan SLA",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("PATCH plan slaId to a different SLA."),
       "200; future tickets on linked accounts use the new SLA; in-flight tickets per documented behaviour.",
       "PATCH /api/v1/supportPlans/{id}", "Desk.settings.UPDATE", DOC_API),
    TC("CRUD-Update", "PATCH plan billingCycle",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("PATCH billingCycle from Monthly to Quarterly."), "200.",
       "PATCH /api/v1/supportPlans/{id}", "Desk.settings.UPDATE", DOC_API),
    TC("CRUD-Delete", "Delete plan with linked accounts",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("DELETE plan id linked to Account A1."),
       "409 IN_USE: detach accounts first.",
       "DELETE /api/v1/supportPlans/{id}", "Desk.settings.DELETE", DOC_API),
    TC("CRUD-Delete", "Delete plan with no links",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("Detach Account; DELETE plan."), "204.",
       "DELETE /api/v1/supportPlans/{id}", "Desk.settings.DELETE", DOC_API),
]

# Account binding
CASES += [
    TC("Binding", "Associate plan with account",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("POST /api/v1/accounts/{aid}/supportPlan {planId}."),
       "200; account.supportPlanId set.",
       "POST /api/v1/accounts/{id}/supportPlan", "Desk.contacts.UPDATE", DOC_API),
    TC("Binding", "Re-associate plan replaces previous",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("POST plan-X then plan-Y on same account."),
       "Latest binding active; history captured.",
       "POST /api/v1/accounts/{id}/supportPlan", "Desk.contacts.UPDATE", DOC_API),
    TC("Binding", "Dissociate support plan",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("DELETE /api/v1/accounts/{aid}/supportPlan."), "200; account.supportPlanId=null.",
       "DELETE /api/v1/accounts/{id}/supportPlan", "Desk.contacts.UPDATE", DOC_API),
    TC("Binding", "List accounts on a plan",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("GET accounts filtered by supportPlanId."),
       "All bound accounts returned.", "GET /api/v1/accounts", "Desk.contacts.READ", DOC_API),
]

# Execution / SLA precedence
CASES += [
    TC("Execution", "Plan SLA supersedes dept SLA on bound account",
       "Positive", "M", "P0", PRE_ADMIN,
       steps("Bind account A1 to Plan-Premium (SLA=Premium); create ticket on A1; dept also has matching SLA-Standard."),
       "ticket.slaId=Premium.", "", "", DOC),
    TC("Execution", "Ticket on unbound account uses dept SLA",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("Account A2 not bound; create ticket; dept SLA matches."),
       "ticket.slaId = matching dept SLA.", "", "", DOC),
    TC("Execution", "Plan removed mid-flight - in-flight tickets",
       "Positive", "M", "P1", PRE_ADMIN,
       steps("Dissociate plan from account while tickets are open."),
       "In-flight tickets either retain Plan SLA or rebind per spec. Document.", "", "", DOC),
    TC("Execution", "Plan with credit hours - decrement on time entry",
       "Positive", "M", "P1", PRE_ADMIN,
       steps("Plan has 10 credit hours; agent logs 2h time entry on a bound ticket."),
       "Plan remaining=8h; visible in Plan dashboard.", "", "", DOC),
    TC("Execution", "Plan exhausted - new tickets behavior",
       "Negative", "M", "P0", PRE_ADMIN,
       steps("Drain plan to 0 credits; create ticket on bound account."),
       "Either tickets accepted with overage flag, or rejected per plan policy. Document.",
       "", "", DOC),
    TC("Execution", "Multiple accounts on same plan share credit pool?",
       "Boundary", "M", "P1", PRE_ADMIN,
       steps("Bind 2 accounts to one plan; log time on each."),
       "Per spec: shared pool OR per-account. Document.", "", "", DOC),
]

# Permission / Validation / Edge
CASES += [
    TC("Permission", "POST without CREATE scope",
       "Negative", "S", "P0", "Token READ.",
       steps("POST /supportPlans."), "401/403.",
       "POST /api/v1/supportPlans", "Desk.settings.READ", DOC_API),
    TC("Permission", "PATCH without UPDATE scope",
       "Negative", "S", "P0", "Token READ.",
       steps("PATCH plan."), "401/403.",
       "PATCH /api/v1/supportPlans/{id}", "Desk.settings.READ", DOC_API),
    TC("Permission", "DELETE without DELETE scope",
       "Negative", "S", "P0", "Token UPDATE.",
       steps("DELETE plan."), "401/403.",
       "DELETE /api/v1/supportPlans/{id}", "Desk.settings.UPDATE", DOC_API),
    TC("Permission", "Cross-tenant access",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("Auth Org A access plan from Org B."), "404.",
       "GET /api/v1/supportPlans/{id}", "Desk.settings.READ", DOC_API),
    TC("Profile", "Admin UI CRUD",
       "Positive", "S", "P0", "Admin profile.",
       steps("Setup -> Customers -> Support Plans; CRUD."), "All ops succeed.", "", "", DOC),
    TC("Profile", "Custom profile w/o 'Manage Customers'",
       "Negative", "S", "P1", "Custom profile.",
       steps("Open Plans setup."), "Read-only/hidden.", "", "", DOC),
    TC("Validation", "Required: name",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("POST without name."), "400.", "POST /api/v1/supportPlans", "Desk.settings.CREATE", DOC_API),
    TC("Validation", "Required: type",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("POST without type."), "400.", "POST /api/v1/supportPlans", "Desk.settings.CREATE", DOC_API),
    TC("Validation", "billingCycle enum",
       "Negative", "S", "P1", PRE_ADMIN,
       steps("POST billingCycle='Daily' (not in spec)."), "400.",
       "POST /api/v1/supportPlans", "Desk.settings.CREATE", DOC_API),
    TC("Validation", "Negative credit hours",
       "Negative", "S", "P1", PRE_ADMIN,
       steps("POST creditHours=-5."), "400 INVALID_DATA.",
       "POST /api/v1/supportPlans", "Desk.settings.CREATE", DOC_API),
    TC("Edge", "Audit log captures plan + binding mutations",
       "Positive", "S", "P0", "Admin profile.",
       steps("Run CRUD + bind/unbind; check audit log."),
       "All actions present.", "", "", DOC),
    TC("Edge", "i18n plan name",
       "Positive", "S", "P2", PRE_ADMIN,
       steps("Name='プレミアムサポート'."), "Round-trip OK.",
       "POST /api/v1/supportPlans", "Desk.settings.CREATE", DOC_API),
]


def main() -> int:
    out = pathlib.Path(__file__).resolve().parent
    build("SP", "Support Plans", CASES, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
