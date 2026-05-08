"""
Source of truth for the SLA test-case workbook.

Run:
    python3 docs/zohodesk/test-cases/_build_sla.py

Produces, in this folder:
    sla.csv    Google-Sheets / Excel friendly CSV (UTF-8, BOM-prefixed
               so Excel autodetects it).
    sla.xlsx   Excel workbook with three sheets:
                 - Test Cases (the matrix)
                 - Coverage   (counts by Module/Category/Priority)
                 - Legend     (column meanings, scope notes)

Schema:
    ID              TC-SLA-NNN
    Module          CRUD-Create / CRUD-Read / CRUD-Update / CRUD-Delete /
                    CRUD-Reorder / CRUD-Targets / Validation /
                    Permission / Profile / Execution-Timer /
                    Execution-Escalation / Execution-BHours /
                    Execution-Precedence / Looping / EscalationStatus /
                    Edge
    Capability      One-line feature label.
    Category        Positive / Negative / Boundary
    Size            S / M / L  (relative effort)
    Priority        P0 / P1 / P2 / P3
    Preconditions   What must be true before running the case.
    Steps           Numbered, one per line.
    Expected Result Pass criterion.
    API Endpoint    Method + path (where the case is API-driven).
    OAuth Scope     Required scope (where applicable).
    Document Ref    "06a-sla-api-spec.md", "06-sla.md", or external link.
    Status          Empty (to be filled by the tester).
    Notes           Free text.
"""
from __future__ import annotations

import csv
import io
import pathlib
import sys
from dataclasses import dataclass, asdict
from typing import Iterable

OUT_DIR = pathlib.Path(__file__).resolve().parent
DOC_API = "06a-sla-api-spec.md"
DOC_FEATURE = "06-sla.md"

HEADERS = [
    "ID",
    "Module",
    "Capability",
    "Category",
    "Size",
    "Priority",
    "Preconditions",
    "Steps",
    "Expected Result",
    "API Endpoint",
    "OAuth Scope",
    "Document Ref",
    "Status",
    "Notes",
]


@dataclass
class TC:
    module: str
    capability: str
    category: str
    size: str
    priority: str
    preconditions: str
    steps: str
    expected: str
    endpoint: str = ""
    scope: str = ""
    doc_ref: str = DOC_API
    status: str = ""
    notes: str = ""


# ---- Helpers ---------------------------------------------------------------

def steps(*lines: str) -> str:
    return "\n".join(f"{i+1}. {ln}" for i, ln in enumerate(lines))


# Common preconditions
PRE_ADMIN_API = (
    "Valid OAuth token for an admin user; orgId header set; at least one "
    "department exists; a Business Hours set and at least one Email "
    "Template are pre-configured."
)
PRE_AGENT_API = (
    "Valid OAuth token for a non-admin agent (Agent profile); orgId set."
)
PRE_LIGHT_AGENT_API = (
    "Valid OAuth token for a Light Agent profile; orgId set."
)
PRE_TICKET = (
    "An SLA exists in the department whose `executeOn.events` includes "
    "`CREATE`/`EDIT`/`REPLY` and whose criteria will match the ticket "
    "created in the case."
)
PRE_BHOURS = (
    "Business Hours set 'Mon-Fri 09:00-18:00 IST' configured; Holiday List "
    "'IN-Holidays' attached; SLA target uses both."
)


# ---- Test cases ------------------------------------------------------------

CASES: list[TC] = []


# === CRUD - Create =========================================================
CASES += [
    TC("CRUD-Create", "Create SLA - happy path (single target, single level)",
       "Positive", "M", "P0", PRE_ADMIN_API,
       steps(
           "POST /api/v1/sla with required fields (name, departmentId, executeOn, targets[1] each with resolutionDueIn=12 HOUR, responseDueIn=2 HOUR).",
           "Capture the returned `id`, `slaGroupId`, and target `id`.",
           "GET /api/v1/sla/{id} and assert the round-trip equals the request.",
       ),
       "201 with full SLA payload, server-assigned ids, isActive=true by default, target.level='1' assigned, criteriaDetails defaults present.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("CRUD-Create", "Create SLA - multi-target with criteria",
       "Positive", "L", "P0", PRE_ADMIN_API,
       steps(
           "POST /api/v1/sla with targets=[{criteriaDetails matches priority=High}, {criteriaDetails empty -> default}].",
           "Verify both targets persist in order with distinct `id`s under the same `slaGroupId`.",
       ),
       "Both targets stored; later GET returns them in insertion order; matching engine uses high-priority target first, then default.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("CRUD-Create", "Create SLA - executeOnlyWithAccount=true",
       "Positive", "M", "P1", PRE_ADMIN_API,
       steps(
           "POST /api/v1/sla with executeOnlyWithAccount=true.",
           "Create a ticket WITHOUT an account that matches criteria.",
           "Create another ticket WITH an account that matches criteria.",
       ),
       "Account-less ticket is NOT bound to this SLA (slaName/slaId empty or default-SLA); account-bound ticket IS bound.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("CRUD-Create", "Create SLA - calculateDueDateFromTicketCreatedTime=true vs false",
       "Positive", "M", "P1", PRE_ADMIN_API,
       steps(
           "Create SLA A with calculateDueDateFromTicketCreatedTime=true.",
           "Create SLA B with calculateDueDateFromTicketCreatedTime=false (default - anchor to last modified).",
           "Create matching tickets, edit each after 30 minutes, and observe `dueDate` recompute.",
       ),
       "Ticket under A keeps dueDate anchored to createdTime; ticket under B re-anchors to latest modified.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("CRUD-Create", "Create SLA - executeOn.events = [REPLY] only",
       "Positive", "M", "P1", PRE_ADMIN_API,
       steps(
           "POST SLA with executeOn.events=['REPLY'].",
           "Create a ticket: SLA should NOT bind on CREATE.",
           "Add a customer reply: SLA engine should now evaluate.",
       ),
       "On CREATE, ticket has no SLA bound; after first REPLY, SLA fields populated.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("CRUD-Create", "Create SLA - triggerFieldInfo.type=ALL with multiple fieldIds",
       "Positive", "M", "P1", PRE_ADMIN_API,
       steps(
           "POST SLA with triggerFieldInfo={type: ALL, fieldIds:[priority, channel]}.",
           "Edit ticket changing only priority -> engine should NOT re-evaluate.",
           "Edit ticket changing both priority AND channel -> engine SHOULD re-evaluate.",
       ),
       "Engine triggers only when ALL listed fields change in the same edit. With type=ANY, the case must change to fire on either.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("CRUD-Create", "Create SLA - response < resolution",
       "Positive", "S", "P0", PRE_ADMIN_API,
       steps(
           "POST SLA with responseDueIn=2 HOUR, resolutionDueIn=12 HOUR.",
       ),
       "Created successfully; response timer cannot exceed resolution timer.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("CRUD-Create", "Create SLA - response > resolution (invalid)",
       "Negative", "S", "P0", PRE_ADMIN_API,
       steps(
           "POST SLA with responseDueIn=24 HOUR, resolutionDueIn=12 HOUR.",
       ),
       "400/422 with errorCode INVALID_DATA: response time cannot exceed resolution time.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("CRUD-Create", "Create SLA - duplicate name in same department",
       "Negative", "S", "P1", PRE_ADMIN_API,
       steps(
           "POST SLA name='Gold Tier Customer SLA' (already exists).",
       ),
       "400/422 with errorCode DUPLICATE_DATA; existing SLA unchanged.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("CRUD-Create", "Create SLA - same name across different departments",
       "Positive", "S", "P2", PRE_ADMIN_API,
       steps(
           "POST SLA name='Gold Tier Customer SLA' in Department B (already exists in A).",
       ),
       "201 OK; SLA names are unique per-department, not org-wide.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("CRUD-Create", "Create SLA - missing required `name`",
       "Negative", "S", "P0", PRE_ADMIN_API,
       steps("POST /api/v1/sla without `name`."),
       "400 with errorCode MANDATORY_FIELD_MISSING: name.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("CRUD-Create", "Create SLA - missing required `departmentId`",
       "Negative", "S", "P0", PRE_ADMIN_API,
       steps("POST /api/v1/sla with no departmentId."),
       "400 MANDATORY_FIELD_MISSING: departmentId.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("CRUD-Create", "Create SLA - missing required `targets`",
       "Negative", "S", "P0", PRE_ADMIN_API,
       steps("POST /api/v1/sla with targets=[]."),
       "400 MANDATORY_FIELD_MISSING / INVALID_DATA: at least one target required.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("CRUD-Create", "Create SLA - target with invalid resolutionTimeUnit",
       "Negative", "S", "P1", PRE_ADMIN_API,
       steps("POST with target.resolutionTimeUnit='WEEK' (not in MINUTE/HOUR/DAY)."),
       "400 INVALID_DATA: resolutionTimeUnit out of allowed set.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),
]


# === CRUD - Read / List / Get ==============================================
CASES += [
    TC("CRUD-Read", "Get SLA by id - happy path",
       "Positive", "S", "P0", PRE_ADMIN_API,
       steps("GET /api/v1/sla/{slaId}."),
       "200 with full SLA including all targets, escalations and recipient blocks.",
       "GET /api/v1/sla/{sla_Id}", "Desk.settings.READ"),

    TC("CRUD-Read", "Get SLA by id - non-existent id",
       "Negative", "S", "P0", PRE_ADMIN_API,
       steps("GET /api/v1/sla/9999999999999999."),
       "404 URL_ROUTING_NOT_EXISTS or INVALID_DATA: 'No such SLA exists'.",
       "GET /api/v1/sla/{sla_Id}", "Desk.settings.READ"),

    TC("CRUD-Read", "List SLAs - happy path with departmentId only",
       "Positive", "S", "P0", PRE_ADMIN_API,
       steps("GET /api/v1/sla?departmentId={dept}."),
       "200 with `data` list of SLAs; default page size applied.",
       "GET /api/v1/sla", "Desk.settings.READ"),

    TC("CRUD-Read", "List SLAs - missing required departmentId",
       "Negative", "S", "P0", PRE_ADMIN_API,
       steps("GET /api/v1/sla (no query params)."),
       "400 MANDATORY_FIELD_MISSING: departmentId.",
       "GET /api/v1/sla", "Desk.settings.READ"),

    TC("CRUD-Read", "List SLAs - filter status=ACTIVE",
       "Positive", "S", "P1", PRE_ADMIN_API,
       steps(
           "Ensure dept has at least one ACTIVE and one INACTIVE SLA.",
           "GET /api/v1/sla?departmentId={dept}&status=ACTIVE.",
       ),
       "Only isActive=true SLAs returned.",
       "GET /api/v1/sla", "Desk.settings.READ"),

    TC("CRUD-Read", "List SLAs - pagination from/limit",
       "Positive", "M", "P1", PRE_ADMIN_API,
       steps(
           "Create 5 SLAs in dept.",
           "GET /api/v1/sla?departmentId={dept}&from=1&limit=2.",
           "GET /api/v1/sla?departmentId={dept}&from=3&limit=2.",
       ),
       "Page 1 returns first 2; page 2 returns next 2; ordering stable across calls.",
       "GET /api/v1/sla", "Desk.settings.READ"),

    TC("CRUD-Read", "List SLAs - limit boundary",
       "Boundary", "S", "P1", PRE_ADMIN_API,
       steps(
           "GET ...&limit=0 -> reject.",
           "GET ...&limit=1 -> 1 result max.",
           "GET ...&limit=100 -> 100 results max.",
           "GET ...&limit=101 -> reject.",
       ),
       "limit out of [1,100] -> 400 INVALID_DATA; values inside range respected.",
       "GET /api/v1/sla", "Desk.settings.READ"),

    TC("CRUD-Read", "Meta-info - happy path",
       "Positive", "S", "P1", PRE_ADMIN_API,
       steps("GET /api/v1/SLAsMetaInfo?departmentId={dept}."),
       "200 with light list (id, name, departmentId, isActive); does not return targets.",
       "GET /api/v1/SLAsMetaInfo", "Desk.settings.READ"),

    TC("CRUD-Read", "Meta-info - limit boundary",
       "Boundary", "S", "P2", PRE_ADMIN_API,
       steps("GET /api/v1/SLAsMetaInfo with limit=0, 1, 50, 51."),
       "Allowed [1,50]; 0 and 51 -> 400 INVALID_DATA.",
       "GET /api/v1/SLAsMetaInfo", "Desk.settings.READ"),
]


# === CRUD - Update =========================================================
CASES += [
    TC("CRUD-Update", "Update SLA name & description only",
       "Positive", "S", "P0", PRE_ADMIN_API,
       steps("PATCH /api/v1/sla/{id} with {name, description} only."),
       "200 with updated fields; targets and escalations untouched; modifiedBy/modifiedTime updated.",
       "PATCH /api/v1/sla/{sla_Id}", "Desk.settings.UPDATE"),

    TC("CRUD-Update", "Update SLA - targets replaces all (destructive)",
       "Positive", "M", "P0", PRE_ADMIN_API,
       steps(
           "Note original target ids.",
           "PATCH /api/v1/sla/{id} with targets=[<single new target>].",
           "GET /api/v1/sla/{id}.",
       ),
       "Old targets are replaced (new ids); per spec 'targets - replaces all existing targets'.",
       "PATCH /api/v1/sla/{sla_Id}", "Desk.settings.UPDATE"),

    TC("CRUD-Update", "Update SLA - flip isActive false -> true",
       "Positive", "S", "P0", PRE_ADMIN_API,
       steps(
           "PATCH isActive=false -> existing tickets keep their SLA but new tickets do not bind.",
           "PATCH isActive=true -> new tickets bind again.",
       ),
       "Active flag toggled; ticket-engine respects flag from the next evaluation onward.",
       "PATCH /api/v1/sla/{sla_Id}", "Desk.settings.UPDATE"),

    TC("CRUD-Update", "Update SLA - change executeOn.events from [CREATE,EDIT] to [CREATE]",
       "Positive", "M", "P1", PRE_ADMIN_API,
       steps(
           "Create ticket; edit it -> SLA fields recompute.",
           "PATCH executeOn.events=['CREATE'] only.",
           "Edit the ticket again.",
       ),
       "After PATCH, EDIT no longer re-evaluates the SLA on this ticket.",
       "PATCH /api/v1/sla/{sla_Id}", "Desk.settings.UPDATE"),

    TC("CRUD-Update", "Update SLA - change response/resolution times mid-flight",
       "Positive", "M", "P1", PRE_ADMIN_API,
       steps(
           "Create matching ticket; record dueDate, responseDueDate.",
           "PATCH SLA: shorten resolutionDueIn from 12h to 2h.",
           "Re-evaluate ticket (edit it, or wait for next sync).",
       ),
       "Existing ticket's dueDate is recomputed using the new target on next evaluation; isOverdue may flip true if past new due.",
       "PATCH /api/v1/sla/{sla_Id}", "Desk.settings.UPDATE"),

    TC("CRUD-Update", "Update SLA - reduce target count from 2 to 1",
       "Positive", "M", "P1", PRE_ADMIN_API,
       steps(
           "PATCH SLA with only the second target in body.",
           "Verify a ticket previously matching the dropped target is re-routed.",
       ),
       "Dropped target persisted out; tickets fall back to remaining target's criteria or default SLA.",
       "PATCH /api/v1/sla/{sla_Id}", "Desk.settings.UPDATE"),

    TC("CRUD-Update", "Update SLA - cannot change departmentId",
       "Negative", "S", "P1", PRE_ADMIN_API,
       steps("PATCH with departmentId of another department."),
       "departmentId is immutable on PATCH; either ignored or 400 INVALID_DATA.",
       "PATCH /api/v1/sla/{sla_Id}", "Desk.settings.UPDATE"),

    TC("CRUD-Update", "Update SLA - non-existent id",
       "Negative", "S", "P1", PRE_ADMIN_API,
       steps("PATCH /api/v1/sla/9999."),
       "404.",
       "PATCH /api/v1/sla/{sla_Id}", "Desk.settings.UPDATE"),

    TC("CRUD-Update", "Update SLA - empty body",
       "Negative", "S", "P2", PRE_ADMIN_API,
       steps("PATCH /api/v1/sla/{id} with {}."),
       "400 INVALID_DATA / no-op response with descriptive message.",
       "PATCH /api/v1/sla/{sla_Id}", "Desk.settings.UPDATE"),

    TC("CRUD-Update", "Update SLA - long description (boundary)",
       "Boundary", "S", "P2", PRE_ADMIN_API,
       steps("PATCH description with 5000 chars; then 5001 chars."),
       "Within max length: 200; over: 400 INVALID_DATA: max length exceeded.",
       "PATCH /api/v1/sla/{sla_Id}", "Desk.settings.UPDATE"),
]


# === CRUD - Delete =========================================================
CASES += [
    TC("CRUD-Delete", "Delete SLA - happy path",
       "Positive", "S", "P0", PRE_ADMIN_API,
       steps("DELETE /api/v1/sla/{id}.", "GET /api/v1/sla/{id}."),
       "204 on delete; subsequent GET -> 404.",
       "DELETE /api/v1/sla/{sla_Id}", "Desk.settings.DELETE"),

    TC("CRUD-Delete", "Delete SLA - tickets currently bound to it",
       "Positive", "M", "P0", PRE_ADMIN_API,
       steps(
           "Bind 5 tickets to SLA X.",
           "DELETE SLA X.",
           "GET each ticket; observe slaName/slaId.",
       ),
       "Either: (a) bound tickets fall back to default SLA, or (b) API returns 409/422 if deletion is blocked while in use - whichever the spec defines. Document which.",
       "DELETE /api/v1/sla/{sla_Id}", "Desk.settings.DELETE"),

    TC("CRUD-Delete", "Delete SLA - referenced by Support Plan/Account",
       "Negative", "M", "P1", PRE_ADMIN_API,
       steps("DELETE SLA X that is associated with Account A via 'Account SLA'."),
       "409/422 IN_USE: detach from accounts/plans first; SLA preserved.",
       "DELETE /api/v1/sla/{sla_Id}", "Desk.settings.DELETE"),

    TC("CRUD-Delete", "Delete SLA - non-existent id",
       "Negative", "S", "P2", PRE_ADMIN_API,
       steps("DELETE /api/v1/sla/9999."),
       "404 / idempotent 204 (per spec).",
       "DELETE /api/v1/sla/{sla_Id}", "Desk.settings.DELETE"),

    TC("CRUD-Delete", "Delete SLA - default SLA cannot be deleted",
       "Negative", "S", "P0", PRE_ADMIN_API,
       steps("DELETE the system Default SLA id."),
       "Forbidden: 'Default SLA cannot be deleted'.",
       "DELETE /api/v1/sla/{sla_Id}", "Desk.settings.DELETE"),

    TC("CRUD-Delete", "Delete SLA - is idempotent on second call",
       "Positive", "S", "P2", PRE_ADMIN_API,
       steps("DELETE same id twice."),
       "Second call returns 404 (or 204 if API is idempotent); state remains deleted.",
       "DELETE /api/v1/sla/{sla_Id}", "Desk.settings.DELETE"),
]


# === CRUD - Reorder ========================================================
CASES += [
    TC("CRUD-Reorder", "Reorder SLAs - normal happy path",
       "Positive", "S", "P0", PRE_ADMIN_API,
       steps(
           "List SLAs in dept; capture ids in current order [A,B,C].",
           "POST /api/v1/sla/reorder with ids=[C,A,B].",
           "List SLAs again.",
       ),
       "200; new order persisted; ticket-engine evaluates SLAs in C->A->B precedence.",
       "POST /api/v1/sla/reorder", "Desk.settings.UPDATE"),

    TC("CRUD-Reorder", "Reorder - subset of ids only",
       "Negative", "S", "P1", PRE_ADMIN_API,
       steps("POST reorder with ids=[A,C] when dept actually has [A,B,C]."),
       "400 INVALID_DATA: ids list must contain all SLAs in the department.",
       "POST /api/v1/sla/reorder", "Desk.settings.UPDATE"),

    TC("CRUD-Reorder", "Reorder - includes alien id from another department",
       "Negative", "S", "P1", PRE_ADMIN_API,
       steps("POST reorder with id from another department."),
       "400 INVALID_DATA.",
       "POST /api/v1/sla/reorder", "Desk.settings.UPDATE"),

    TC("CRUD-Reorder", "Reorder - duplicates in ids",
       "Negative", "S", "P2", PRE_ADMIN_API,
       steps("POST reorder with ids=[A,A,B,C]."),
       "400 INVALID_DATA: duplicate id.",
       "POST /api/v1/sla/reorder", "Desk.settings.UPDATE"),

    TC("CRUD-Reorder", "Reorder - first-match precedence in execution",
       "Positive", "M", "P0", PRE_TICKET,
       steps(
           "Have two SLAs whose criteria both match a ticket: SLA-1 'priority=High', SLA-2 'channel=Email'.",
           "Reorder to put SLA-2 first.",
           "Create a High priority Email ticket.",
       ),
       "Ticket binds to SLA-2 (the now-first matching SLA); slaName='SLA-2'.",
       "POST /api/v1/sla/reorder", "Desk.settings.UPDATE"),
]


# === CRUD - Targets ========================================================
CASES += [
    TC("CRUD-Targets", "Add target - happy path",
       "Positive", "M", "P0", PRE_ADMIN_API,
       steps(
           "POST /api/v1/sla/{id}/targets with new target body.",
       ),
       "200 with target persisted under same slaGroupId; new target id assigned; escalation level numbering starts at 1.",
       "POST /api/v1/sla/{sla_Id}/targets", "Desk.settings.CREATE"),

    TC("CRUD-Targets", "Add target - whenToEscalate range (negative/zero/positive)",
       "Boundary", "M", "P0", PRE_ADMIN_API,
       steps(
           "Add target whose resolutionEscalations contain whenToEscalate values: -45, 0, 30 in MINUTE.",
       ),
       "All three persist; -45 is a 'before due' escalation, 0 is 'at due', +30 is 'after due'.",
       "POST /api/v1/sla/{sla_Id}/targets", "Desk.settings.CREATE"),

    TC("CRUD-Targets", "Add target - escalation with empty recipients",
       "Negative", "S", "P1", PRE_ADMIN_API,
       steps(
           "Add target with one resolutionEscalation having all recipient arrays empty AND no template.",
       ),
       "400 INVALID_DATA: an escalation must have at least one recipient or one notification template.",
       "POST /api/v1/sla/{sla_Id}/targets", "Desk.settings.CREATE"),

    TC("CRUD-Targets", "Add target - businessHourId binding",
       "Positive", "S", "P1", PRE_BHOURS,
       steps("Add target with valid businessHourId."),
       "Persisted; SLA timer for this target uses the assigned BH.",
       "POST /api/v1/sla/{sla_Id}/targets", "Desk.settings.CREATE"),

    TC("CRUD-Targets", "Add target - businessHourId from another org",
       "Negative", "S", "P1", PRE_ADMIN_API,
       steps("Add target with a businessHourId not visible to caller's org/dept."),
       "400 INVALID_DATA / 403.",
       "POST /api/v1/sla/{sla_Id}/targets", "Desk.settings.CREATE"),

    TC("CRUD-Targets", "Update target - shorten resolution due",
       "Positive", "M", "P0", PRE_ADMIN_API,
       steps(
           "PATCH /api/v1/sla/{slaId}/targets/{tgtId} with resolutionDueIn=2 HOUR.",
           "Re-evaluate any ticket bound to this target.",
       ),
       "200; ticket dueDate recomputed; isOverdue may flip true.",
       "PATCH /api/v1/sla/{sla_Id}/targets/{target_Id}", "Desk.settings.UPDATE"),

    TC("CRUD-Targets", "Update target - response/resolution unit mismatch",
       "Negative", "S", "P1", PRE_ADMIN_API,
       steps("PATCH target with responseTimeUnit=DAY but responseDueIn=null."),
       "400 INVALID_DATA: unit without value (or vice-versa).",
       "PATCH /api/v1/sla/{sla_Id}/targets/{target_Id}", "Desk.settings.UPDATE"),

    TC("CRUD-Targets", "Delete target - last remaining target",
       "Negative", "S", "P0", PRE_ADMIN_API,
       steps("Delete the only target on an SLA."),
       "400/422: an SLA must have at least one target. Either delete the SLA or add another target first.",
       "DELETE /api/v1/sla/{sla_Id}/targets/{target_Id}", "Desk.settings.DELETE"),

    TC("CRUD-Targets", "Delete target - non-existent",
       "Negative", "S", "P2", PRE_ADMIN_API,
       steps("DELETE /api/v1/sla/{slaId}/targets/9999."),
       "404.",
       "DELETE /api/v1/sla/{sla_Id}/targets/{target_Id}", "Desk.settings.DELETE"),

    TC("CRUD-Targets", "Add target - escalation field update with bogus agentId",
       "Negative", "S", "P1", PRE_ADMIN_API,
       steps("Add target whose escalationFieldUpdate.agentId is for an agent in another department."),
       "400 INVALID_DATA: agent must belong to the SLA's department.",
       "POST /api/v1/sla/{sla_Id}/targets", "Desk.settings.CREATE"),

    TC("CRUD-Targets", "Add target - response only (no resolution escalations)",
       "Positive", "S", "P2", PRE_ADMIN_API,
       steps("Add target with resolutionEscalations=[] and responseEscalations=[<one level>]."),
       "Allowed; only response escalations fire.",
       "POST /api/v1/sla/{sla_Id}/targets", "Desk.settings.CREATE"),

    TC("CRUD-Targets", "Add target - more than supported escalation levels",
       "Boundary", "M", "P2", PRE_ADMIN_API,
       steps("Add target with 10 escalation levels under resolutionEscalations."),
       "Either accepted (server auto-numbers level 1..10) or rejected at the documented max - assert error code on rejection.",
       "POST /api/v1/sla/{sla_Id}/targets", "Desk.settings.CREATE"),
]


# === Validation ============================================================
CASES += [
    TC("Validation", "Reject `name` length 0",
       "Negative", "S", "P0", PRE_ADMIN_API,
       steps("POST/PATCH with name=''."),
       "400 INVALID_DATA: name cannot be empty.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("Validation", "Reject `name` length over max",
       "Boundary", "S", "P1", PRE_ADMIN_API,
       steps("POST with name=200-char string, then 201-char."),
       "200 at max; 400 over max (errorCode INVALID_DATA: max length exceeded).",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("Validation", "Reject HTML/script in name (XSS hardening)",
       "Negative", "S", "P1", PRE_ADMIN_API,
       steps("POST with name='<script>alert(1)</script>'."),
       "Stored sanitised or rejected; UI renders escaped (no script execution in setup pages).",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("Validation", "executeOn.events - empty array",
       "Negative", "S", "P0", PRE_ADMIN_API,
       steps("POST with executeOn.events=[]."),
       "400 INVALID_DATA: at least one event required.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("Validation", "executeOn.events - unknown value",
       "Negative", "S", "P0", PRE_ADMIN_API,
       steps("POST with executeOn.events=['DELETE']."),
       "400 INVALID_DATA: only CREATE/EDIT/REPLY allowed.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("Validation", "executeOn.triggerFieldInfo.type unknown",
       "Negative", "S", "P1", PRE_ADMIN_API,
       steps("POST with type='SOME'."),
       "400 INVALID_DATA: type must be ANY or ALL.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("Validation", "executeOn.triggerFieldInfo.fieldIds with foreign field id",
       "Negative", "S", "P1", PRE_ADMIN_API,
       steps("POST with fieldIds=[<id of a field in a different module>]."),
       "400 INVALID_DATA: field not on Tickets in this department.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("Validation", "Target.resolutionDueIn must be > 0",
       "Boundary", "S", "P0", PRE_ADMIN_API,
       steps(
           "POST target with resolutionDueIn=0 -> reject.",
           "POST target with resolutionDueIn=-5 -> reject.",
           "POST target with resolutionDueIn=1 -> accept.",
       ),
       "<=0 rejected; positive accepted.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("Validation", "whenToEscalate string vs int (response example shows '0')",
       "Positive", "S", "P2", PRE_ADMIN_API,
       steps("POST with whenToEscalate as int (-30) and as string ('-30')."),
       "Both accepted (per response examples mixing types). Document which canonical form the API stores.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("Validation", "Escalation timeunit / value pair must agree",
       "Negative", "S", "P1", PRE_ADMIN_API,
       steps("POST escalation with escalationTimeUnit=HOUR and whenToEscalate=999999999."),
       "Either: range error, or accepted but visibly clamped. Document.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("Validation", "Notification template id from another department",
       "Negative", "S", "P1", PRE_ADMIN_API,
       steps("POST escalation with agentNotificationTemplateId from a different department."),
       "400 INVALID_DATA: template not visible to this department.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("Validation", "escalationRecepients.totalRecepientsCount is server-computed",
       "Negative", "S", "P3", PRE_ADMIN_API,
       steps("POST escalation supplying totalRecepientsCount=99."),
       "Server overrides with computed value; documented attribute is read-only.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),
]


# === Permission (OAuth scopes) =============================================
CASES += [
    TC("Permission", "POST /sla without Desk.settings.CREATE",
       "Negative", "S", "P0",
       "OAuth token scoped only to Desk.settings.READ.",
       steps("POST /api/v1/sla."),
       "401/403 with errorCode INVALID_OAUTH or SCOPE_MISMATCH.",
       "POST /api/v1/sla", "Desk.settings.READ"),

    TC("Permission", "PATCH /sla without Desk.settings.UPDATE",
       "Negative", "S", "P0",
       "Token scoped Desk.settings.READ only.",
       steps("PATCH /api/v1/sla/{id}."),
       "401/403 SCOPE_MISMATCH.",
       "PATCH /api/v1/sla/{sla_Id}", "Desk.settings.READ"),

    TC("Permission", "DELETE /sla without Desk.settings.DELETE",
       "Negative", "S", "P0",
       "Token scoped Desk.settings.UPDATE.",
       steps("DELETE /api/v1/sla/{id}."),
       "401/403 SCOPE_MISMATCH.",
       "DELETE /api/v1/sla/{sla_Id}", "Desk.settings.UPDATE"),

    TC("Permission", "GET /sla with no orgId header",
       "Negative", "S", "P0", PRE_ADMIN_API,
       steps("Send GET without orgId header."),
       "400 OAUTH_ORG_MISMATCH or MANDATORY_HEADER_MISSING.",
       "GET /api/v1/sla", "Desk.settings.READ"),

    TC("Permission", "GET /sla with orgId from a different org",
       "Negative", "S", "P0", PRE_ADMIN_API,
       steps("Send GET with orgId of another org the user is not a member of."),
       "401 INVALID_OAUTH / 403.",
       "GET /api/v1/sla", "Desk.settings.READ"),

    TC("Permission", "Expired access token",
       "Negative", "S", "P0", PRE_ADMIN_API,
       steps("Use a deliberately expired access token."),
       "401 INVALID_OAUTH; refresh required.",
       "GET /api/v1/sla", "Desk.settings.READ"),

    TC("Permission", "POST /sla/escalationStatus uses Desk.automations.UPDATE not settings",
       "Positive", "S", "P0", PRE_ADMIN_API,
       steps(
           "Token scoped Desk.settings.UPDATE only -> POST escalationStatus -> 403.",
           "Token re-issued with Desk.automations.UPDATE -> POST escalationStatus -> 200.",
       ),
       "escalationStatus is a separate scope; assert documented mapping.",
       "POST /api/v1/sla/escalationStatus", "Desk.automations.UPDATE"),

    TC("Permission", "GET /sla/escalationStatus needs Desk.automations.READ",
       "Negative", "S", "P0", PRE_ADMIN_API,
       steps("Token scoped only Desk.settings.READ -> GET escalationStatus."),
       "403 SCOPE_MISMATCH.",
       "GET /api/v1/sla/escalationStatus", "Desk.automations.READ"),

    TC("Permission", "Cross-tenant SLA access",
       "Negative", "S", "P0", PRE_ADMIN_API,
       steps("Authenticate against Org A, GET an SLA id that belongs to Org B."),
       "404 (do not leak existence across orgs).",
       "GET /api/v1/sla/{sla_Id}", "Desk.settings.READ"),

    TC("Permission", "Light Agent token cannot mutate",
       "Negative", "S", "P1", PRE_LIGHT_AGENT_API,
       steps("POST/PATCH/DELETE on /sla."),
       "403 FORBIDDEN; Light Agents are read-only by design.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),
]


# === Profile (UI/role-based admin permissions) =============================
CASES += [
    TC("Profile", "Administrator profile - full UI CRUD",
       "Positive", "M", "P0",
       "Admin profile, login UI, dept selected.",
       steps(
           "Setup -> Automation -> Service Level Agreements.",
           "Create, edit, reorder, deactivate, delete SLA via UI.",
       ),
       "All operations succeed; audit log entries created.",
       "", ""),

    TC("Profile", "Supervisor profile - cannot create SLA",
       "Negative", "S", "P0",
       "Supervisor profile.",
       steps("Open Setup -> Automation -> SLAs in UI."),
       "SLA setup hidden or read-only depending on customised profile permissions.",
       "", ""),

    TC("Profile", "Custom profile with 'Manage Automation' permission",
       "Positive", "M", "P1",
       "Custom profile cloned from Agent + 'Manage Automation' enabled.",
       steps("Create/edit SLA via UI."),
       "Operations succeed.",
       "", ""),

    TC("Profile", "Custom profile WITHOUT 'Manage Automation' permission",
       "Negative", "S", "P1",
       "Custom profile cloned from Agent.",
       steps("Open SLA setup in UI."),
       "Read-only or hidden; create/edit/delete buttons disabled.",
       "", ""),

    TC("Profile", "Light Agent profile - cannot view SLA setup",
       "Negative", "S", "P1",
       "Light Agent profile.",
       steps("Try to navigate to Setup -> Automation."),
       "Setup not accessible at all.",
       "", ""),

    TC("Profile", "Department-scoped admin",
       "Positive", "M", "P1",
       "Admin restricted to Department B only.",
       steps(
           "List SLAs in dept A and dept B.",
           "Try to PATCH an SLA in dept A.",
       ),
       "Dept A list returns empty/forbidden; dept A PATCH returns 403.",
       "GET /api/v1/sla", "Desk.settings.READ"),

    TC("Profile", "Multi-department admin sees only assigned departments",
       "Positive", "S", "P2",
       "Admin assigned to depts B and C.",
       steps("GET /api/v1/SLAsMetaInfo across dept ids."),
       "Returns SLAs only for B and C; A omitted.",
       "GET /api/v1/SLAsMetaInfo", "Desk.settings.READ"),

    TC("Profile", "Audit Log captures all SLA changes",
       "Positive", "S", "P0",
       "Admin profile.",
       steps(
           "Create, update, delete, reorder, toggle escalation status.",
           "Open Setup -> Data Administration -> Audit Log.",
       ),
       "Each action recorded with actor, timestamp, before/after where applicable.",
       "", ""),
]


# === Execution - Timer evaluation ==========================================
CASES += [
    TC("Execution-Timer", "responseDueDate is set on CREATE",
       "Positive", "S", "P0", PRE_TICKET,
       steps(
           "Create a matching ticket via API.",
           "GET ticket and inspect responseDueDate, dueDate, slaId, slaName.",
       ),
       "responseDueDate = createdTime + responseDueIn (with BH/holiday math); slaId/slaName populated.",
       "", ""),

    TC("Execution-Timer", "isResponseOverdue flips after first response is sent",
       "Positive", "S", "P1", PRE_TICKET,
       steps(
           "Create matching ticket with responseDueIn=2 HOUR.",
           "Send agent reply at +30 min.",
       ),
       "isResponseOverdue=false because reply sent inside the window; responseDueDate frozen.",
       "", ""),

    TC("Execution-Timer", "isResponseOverdue flips after window without reply",
       "Negative", "S", "P0", PRE_TICKET,
       steps("Create matching ticket; do nothing for 3 hours."),
       "isResponseOverdue=true; first response escalations begin firing per their thresholds.",
       "", ""),

    TC("Execution-Timer", "isResponseDueInOnlyForFirstResponse=true vs false",
       "Positive", "M", "P1", PRE_ADMIN_API,
       steps(
           "Create SLA-A target with isResponseDueInOnlyForFirstResponse=true.",
           "Create SLA-B target with isResponseDueInOnlyForFirstResponse=false.",
           "Walk a ticket through 3 customer replies + 3 agent replies on each.",
       ),
       "A: only first agent reply counts; B: every customer reply restarts the responseDueIn timer until next agent reply.",
       "", ""),

    TC("Execution-Timer", "calculateDueDateFromTicketCreatedTime=true keeps anchor stable",
       "Positive", "M", "P1", PRE_ADMIN_API,
       steps("Edit ticket multiple times; observe dueDate."),
       "dueDate stays anchored to createdTime + resolutionDueIn (with BH math), not modifiedTime.",
       "", ""),

    TC("Execution-Timer", "Pause timer on On-Hold (Time Tracking setting)",
       "Positive", "M", "P0", PRE_TICKET,
       steps(
           "Enable 'Stop Timer on Hold' in Time Tracking settings.",
           "Create ticket; set Status=On Hold for 1 hour; revert to Open.",
       ),
       "dueDate is shifted by +1 hour after un-hold; total elapsed time excludes the hold window.",
       "", ""),

    TC("Execution-Timer", "Resume timer when status leaves On-Hold",
       "Positive", "S", "P0", PRE_TICKET,
       steps("Continue from previous case; observe dueDate after un-hold."),
       "Timer resumes; isOverdue calculated against the shifted dueDate.",
       "", ""),

    TC("Execution-Timer", "Closed ticket stops timers",
       "Positive", "S", "P0", PRE_TICKET,
       steps("Close ticket before due time; check fields."),
       "isOverDue=false; resolution timer stops; resolution-overdue escalations do not fire post-close.",
       "", ""),

    TC("Execution-Timer", "Re-opened ticket resumes timer",
       "Positive", "M", "P1", PRE_TICKET,
       steps("Close ticket; reopen after 30 min."),
       "Resolution timer resumes from where it paused; dueDate updated.",
       "", ""),

    TC("Execution-Timer", "Edit changes priority -> re-evaluates target",
       "Positive", "M", "P0", PRE_TICKET,
       steps(
           "Have SLA with two targets keyed by priority.",
           "Create ticket priority=Low (target A).",
           "Edit priority -> High.",
       ),
       "On EDIT (with executeOn.events including EDIT), engine re-binds to target B and recomputes dueDate.",
       "", ""),
]


# === Execution - Escalation ================================================
CASES += [
    TC("Execution-Escalation", "Level-1 escalation fires at -30 MIN before due",
       "Positive", "M", "P0", PRE_TICKET,
       steps(
           "Configure level 1: whenToEscalate=-30 MIN, agentNotificationTemplateId set.",
           "Create matching ticket with resolutionDueIn=2 HOUR.",
           "Wait until 90 minutes after creation.",
       ),
       "Email sent to configured agent ids exactly once at the -30 mark; not before, not after.",
       "", ""),

    TC("Execution-Escalation", "Level-2 escalation at due time (whenToEscalate=0)",
       "Positive", "S", "P0", PRE_TICKET,
       steps("Wait until exact due time."),
       "Level-2 fires once at due; escalationFieldUpdate applied (e.g. priority=High); contactNotificationTemplate also sent.",
       "", ""),

    TC("Execution-Escalation", "Level-3 fires after due (whenToEscalate=+30 MIN)",
       "Positive", "S", "P1", PRE_TICKET,
       steps("Wait until 30 minutes past due."),
       "Level-3 fires once.",
       "", ""),

    TC("Execution-Escalation", "Levels are idempotent - do not refire",
       "Positive", "M", "P0", PRE_TICKET,
       steps(
           "Trigger all escalation levels.",
           "Edit ticket (e.g. add a comment).",
       ),
       "Already-fired levels do not re-fire on subsequent edits.",
       "", ""),

    TC("Execution-Escalation", "Escalation skipped on closed ticket",
       "Positive", "M", "P0", PRE_TICKET,
       steps(
           "Configure level 1 at -30 MIN before due.",
           "Close ticket immediately after create.",
       ),
       "Level-1 does NOT fire (ticket already resolved).",
       "", ""),

    TC("Execution-Escalation", "Escalation field update - reassign owner",
       "Positive", "M", "P1", PRE_TICKET,
       steps("Configure escalationFieldUpdate.agentId=Agent-2; let escalation fire."),
       "Ticket owner becomes Agent-2; activity history shows the system change.",
       "", ""),

    TC("Execution-Escalation", "Escalation field update - bump priority",
       "Positive", "M", "P1", PRE_TICKET,
       steps("Configure escalationFieldUpdate.priority='High'; trigger escalation."),
       "Ticket priority becomes High.",
       "", ""),

    TC("Execution-Escalation", "Escalation - PRIMARY_CONTACT recipient",
       "Positive", "M", "P1", PRE_TICKET,
       steps("Add otherRecepients=['PRIMARY_CONTACT']; trigger escalation."),
       "Email sent to ticket's primary contact (end-user customer); template variables resolve correctly.",
       "", ""),

    TC("Execution-Escalation", "isEscalatedOnlyDuringBusinessHours=true blocks off-hours fire",
       "Positive", "L", "P0", PRE_BHOURS,
       steps(
           "Set target.isEscalatedOnlyDuringBusinessHours=true.",
           "Make sure the escalation threshold lands at 22:00 (off-hours).",
       ),
       "Escalation does not fire at 22:00; fires at 09:00 of the next business day instead.",
       "", ""),

    TC("Execution-Escalation", "isEscalatedOnlyDuringBusinessHours=false fires off-hours",
       "Positive", "M", "P0", PRE_BHOURS,
       steps("Same as above with isEscalatedOnlyDuringBusinessHours=false."),
       "Escalation fires at 22:00 wall-clock.",
       "", ""),

    TC("Execution-Escalation", "Multiple recipients across roles+teams resolve correctly",
       "Positive", "M", "P1", PRE_TICKET,
       steps(
           "Configure escalationRecepients with agentIds=[a1], roleIds=[r1], teamIds=[t1], roleAndSubOrdinateIds=[r2].",
           "Trigger escalation.",
       ),
       "All resolved members receive the notification once each (de-duplicated when an agent qualifies via multiple paths).",
       "", ""),

    TC("Execution-Escalation", "Notification template missing -> graceful failure",
       "Negative", "S", "P1", PRE_TICKET,
       steps("Delete the agentNotificationTemplate after SLA is created; trigger escalation."),
       "Either: (a) escalation fires with a fallback template, or (b) escalation is skipped and logged. Document either way; no 5xx.",
       "", ""),
]


# === Execution - Business Hours / Holidays =================================
CASES += [
    TC("Execution-BHours", "Timer pauses outside business hours",
       "Positive", "L", "P0", PRE_BHOURS,
       steps(
           "Target with businessHourId=BH(Mon-Fri 09-18 IST), resolutionDueIn=4 HOUR.",
           "Create ticket Friday 17:00.",
       ),
       "dueDate = Monday 12:00 (1h Fri + 3h Mon). Off-hours and weekend excluded.",
       "", ""),

    TC("Execution-BHours", "Timer pauses across a holiday",
       "Positive", "L", "P0", PRE_BHOURS,
       steps("Mark next Monday as a Holiday in IN-Holidays; create same 4-hour resolution ticket Friday 17:00."),
       "dueDate skips the holiday and resolves on Tuesday.",
       "", ""),

    TC("Execution-BHours", "Split shift business hours (9-13 and 14-18)",
       "Positive", "M", "P1", PRE_BHOURS,
       steps("Configure split shift; create 1-hour responseDueIn ticket at 12:30."),
       "Timer pauses at 13:00 and resumes at 14:00; responseDueDate = 14:30.",
       "", ""),

    TC("Execution-BHours", "DST transition forward",
       "Boundary", "L", "P1", PRE_BHOURS,
       steps("Configure BH in a DST-observing TZ; create ticket spanning the spring-forward 02:00 boundary."),
       "dueDate accounts for the lost hour; no double counting.",
       "", ""),

    TC("Execution-BHours", "DST transition backward",
       "Boundary", "L", "P1", PRE_BHOURS,
       steps("Same as above for fall-back."),
       "dueDate accounts for the gained hour.",
       "", ""),

    TC("Execution-BHours", "24x7 target ignores BH",
       "Positive", "S", "P0", PRE_TICKET,
       steps("Target with businessHourId=null; create ticket Saturday 23:00."),
       "Timer runs continuously; dueDate purely arithmetic from createdTime.",
       "", ""),

    TC("Execution-BHours", "BH timezone differs from agent's profile TZ",
       "Positive", "M", "P2", PRE_BHOURS,
       steps("BH in Asia/Kolkata, agent profile in America/New_York."),
       "dueDate is computed in BH timezone, presented to UI in agent's timezone correctly.",
       "", ""),

    TC("Execution-BHours", "Holiday list change recomputes for in-flight tickets",
       "Positive", "M", "P2", PRE_BHOURS,
       steps(
           "Create ticket bound to SLA target.",
           "Add a new holiday between createdTime and dueDate.",
       ),
       "Either: (a) dueDate of in-flight ticket is recomputed on next evaluation, or (b) frozen at create. Document which, and verify consistency.",
       "", ""),
]


# === Execution - Precedence / Default / Support Plan =======================
CASES += [
    TC("Execution-Precedence", "Default SLA covers tickets that match no rule",
       "Positive", "S", "P0", PRE_ADMIN_API,
       steps(
           "Ensure dept has Default SLA + a tightly-scoped 'Gold Tier' SLA.",
           "Create a ticket that fails Gold Tier criteria.",
       ),
       "Ticket binds to Default SLA.",
       "", ""),

    TC("Execution-Precedence", "Multiple matching SLAs - first in order wins",
       "Positive", "M", "P0", PRE_ADMIN_API,
       steps(
           "Two SLAs both match same ticket criteria.",
           "Reorder so SLA-A is first.",
           "Create matching ticket.",
       ),
       "slaId == SLA-A; SLA-B is silent.",
       "POST /api/v1/sla/reorder", "Desk.settings.UPDATE"),

    TC("Execution-Precedence", "Support Plan SLA supersedes department SLA",
       "Positive", "L", "P0", PRE_ADMIN_API,
       steps(
           "Account A is linked to Support Plan with its own SLA.",
           "Create ticket on Account A.",
       ),
       "Ticket SLA = Support Plan SLA, not the matching department SLA.",
       "", ""),

    TC("Execution-Precedence", "executeOnlyWithAccount=true + ticket without account",
       "Positive", "S", "P0", PRE_ADMIN_API,
       steps("Create ticket without Account; SLA scope=executeOnlyWithAccount=true."),
       "SLA does NOT bind; ticket falls back to Default SLA or next matching SLA.",
       "", ""),

    TC("Execution-Precedence", "Inactive SLA is skipped",
       "Positive", "S", "P0", PRE_ADMIN_API,
       steps("Set SLA isActive=false; create matching ticket."),
       "Skipped; next matching SLA wins.",
       "", ""),

    TC("Execution-Precedence", "isActive=false on bound ticket",
       "Positive", "M", "P1", PRE_ADMIN_API,
       steps("Bind ticket; flip SLA isActive=false; edit ticket."),
       "Ticket either keeps existing SLA fields or rebinds to next matching SLA. Document.",
       "", ""),
]


# === Looping - SLA <-> other automations ===================================
LOOPING_REF_TC033 = (
    "Mirrors TC-033/TC-034 in the Workflow chaining sheet: SLA escalation "
    "field updates do NOT re-trigger Workflow rules."
)
CASES += [
    TC("Looping", "SLA escalation field update -> Workflow EDIT does NOT trigger",
       "Positive", "M", "P0", PRE_TICKET,
       steps(
           "WF1 = Workflow on EDIT, criteria 'priority=High', action 'add tag'.",
           "SLA Level-2 escalation: escalationFieldUpdate.priority='High'.",
           "Create ticket with priority=Medium; let escalation fire.",
       ),
       "Ticket priority becomes High via SLA, but WF1 does NOT execute (system change does not re-trigger workflows). " + LOOPING_REF_TC033,
       "", "", DOC_FEATURE),

    TC("Looping", "SLA escalation owner change -> Workflow on owner change does NOT trigger",
       "Positive", "M", "P0", PRE_TICKET,
       steps(
           "WF2 = Workflow on EDIT, criteria 'ticket owner is changed'.",
           "SLA Level-2 escalation: escalationFieldUpdate.agentId=Agent-2.",
           "Trigger escalation.",
       ),
       "Owner changes; WF2 does NOT execute.",
       "", "", DOC_FEATURE),

    TC("Looping", "SLA escalation -> Supervisor rule scan picks it up next cycle",
       "Positive", "M", "P1", PRE_TICKET,
       steps(
           "Supervise rule: 'priority=High AND age>=2h' -> action add tag 'critical'.",
           "Trigger SLA escalation that flips priority=High.",
           "Wait one supervise cycle.",
       ),
       "Tag 'critical' added by Supervisor (Supervisor scans state, doesn't care who set it).",
       "", "", DOC_FEATURE),

    TC("Looping", "SLA escalation -> Blueprint During state condition",
       "Positive", "M", "P1", PRE_TICKET,
       steps(
           "Ticket is inside Blueprint state 'In Progress' that requires Status=Awaiting Customer Response.",
           "SLA escalation flips Status field directly via field update.",
       ),
       "Either Blueprint enforces transitions and rejects the field update, or accepts it and moves the state. Document the actual behaviour.",
       "", "", DOC_FEATURE),

    TC("Looping", "SLA escalation -> Macro trigger",
       "Positive", "S", "P2", PRE_TICKET,
       steps("Macro is purely manual."),
       "SLA escalations cannot trigger Macros - Macros are agent-initiated only.",
       "", "", DOC_FEATURE),

    TC("Looping", "Workflow field update -> SLA re-evaluation",
       "Positive", "M", "P0", PRE_TICKET,
       steps(
           "WF: on CREATE, set priority=High.",
           "SLA criteria: priority=High.",
           "Create ticket.",
       ),
       "SLA evaluates after CREATE pipeline; ticket binds to High SLA target.",
       "", "", DOC_FEATURE),

    TC("Looping", "Workflow on REPLY -> SLA response timer freezes",
       "Positive", "M", "P0", PRE_TICKET,
       steps("Send agent reply via Workflow's 'Send Email Reply'."),
       "responseDueDate is satisfied; isResponseOverdue stays false.",
       "", "", DOC_FEATURE),

    TC("Looping", "SLA field update vs Workflow field update conflict on same field",
       "Negative", "M", "P1", PRE_TICKET,
       steps(
           "WF on CREATE sets classification='General'.",
           "SLA Level-1 escalation also sets classification='Critical'.",
           "Trigger escalation.",
       ),
       "Last writer wins (escalation runs after CREATE pipeline); classification='Critical'.",
       "", "", DOC_FEATURE),

    TC("Looping", "Two SLAs match same ticket - only first fires escalations",
       "Negative", "M", "P0", PRE_ADMIN_API,
       steps("Both SLA-A and SLA-B match; SLA-A is ordered first."),
       "Only SLA-A's escalations fire; SLA-B is fully silent.",
       "POST /api/v1/sla/reorder", "Desk.settings.UPDATE", DOC_FEATURE),

    TC("Looping", "SLA reorder mid-flight does not retroactively re-bind tickets",
       "Positive", "M", "P1", PRE_ADMIN_API,
       steps(
           "Bind 5 tickets to SLA-A.",
           "Reorder to put SLA-B first.",
           "Edit one of the bound tickets.",
       ),
       "Existing tickets remain on SLA-A unless their criteria match SLA-B AND executeOn.events triggers re-eval. Document.",
       "POST /api/v1/sla/reorder", "Desk.settings.UPDATE", DOC_FEATURE),

    TC("Looping", "SLA escalation -> CF -> SLA criteria field update (loop guard)",
       "Negative", "L", "P0", PRE_TICKET,
       steps(
           "SLA escalation calls CF that re-edits a triggerFieldInfo field.",
           "executeOn.events includes EDIT.",
       ),
       "No infinite loop: SLA engine has hop guard, second re-evaluation is suppressed (matches CF hop limit semantics in TC-022/TC-023).",
       "", "", DOC_FEATURE),

    TC("Looping", "Direct Assignment moves ticket to Dept B - SLA in Dept B (re)binds",
       "Positive", "L", "P0", PRE_ADMIN_API,
       steps(
           "Dept A has SLA-A; Dept B has SLA-B.",
           "Direct Assignment rule moves ticket A->B on CREATE.",
       ),
       "Final ticket has slaId=SLA-B; SLA-A escalations are not scheduled.",
       "", "", DOC_FEATURE),
]


# === Escalation Status =====================================================
CASES += [
    TC("EscalationStatus", "Set status=INACTIVE for a department",
       "Positive", "S", "P0", PRE_ADMIN_API,
       steps(
           "POST /api/v1/sla/escalationStatus {departmentId, status:'INACTIVE'}.",
           "Trigger any SLA escalation threshold on a ticket.",
       ),
       "200; no escalation actions or notifications fire while dept is INACTIVE.",
       "POST /api/v1/sla/escalationStatus", "Desk.automations.UPDATE"),

    TC("EscalationStatus", "Set status=ACTIVE re-enables escalations",
       "Positive", "S", "P0", PRE_ADMIN_API,
       steps(
           "POST escalationStatus ACTIVE.",
           "Trigger threshold.",
       ),
       "200; escalations resume firing.",
       "POST /api/v1/sla/escalationStatus", "Desk.automations.UPDATE"),

    TC("EscalationStatus", "Get current status",
       "Positive", "S", "P1", PRE_ADMIN_API,
       steps("GET /api/v1/sla/escalationStatus?departmentId=..."),
       "200 with {departmentId, status}.",
       "GET /api/v1/sla/escalationStatus", "Desk.automations.READ"),

    TC("EscalationStatus", "Invalid status value",
       "Negative", "S", "P1", PRE_ADMIN_API,
       steps("POST escalationStatus status='PAUSED'."),
       "400 INVALID_DATA.",
       "POST /api/v1/sla/escalationStatus", "Desk.automations.UPDATE"),

    TC("EscalationStatus", "Missing departmentId",
       "Negative", "S", "P1", PRE_ADMIN_API,
       steps("POST escalationStatus without departmentId."),
       "400 MANDATORY_FIELD_MISSING.",
       "POST /api/v1/sla/escalationStatus", "Desk.automations.UPDATE"),

    TC("EscalationStatus", "Inactive at dept level still allows SLA CRUD",
       "Positive", "S", "P2", PRE_ADMIN_API,
       steps("Set INACTIVE; POST a new SLA."),
       "SLA created OK (escalation status only gates the firing of escalations, not config).",
       "POST /api/v1/sla", "Desk.settings.CREATE"),
]


# === Edge / cross-cutting ==================================================
CASES += [
    TC("Edge", "Bulk create 50 SLAs in one department",
       "Boundary", "L", "P2", PRE_ADMIN_API,
       steps("Loop POST /api/v1/sla 50 times."),
       "All created (or rate-limited per API Credit policy); list endpoint paginates correctly.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("Edge", "Rate-limit (429) handling",
       "Negative", "M", "P1", PRE_ADMIN_API,
       steps("Burst >max-allowed POSTs in 1 minute."),
       "429 with Retry-After-style headers; existing data unaffected; client backs off correctly.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("Edge", "Concurrent PATCH on same SLA",
       "Negative", "L", "P1", PRE_ADMIN_API,
       steps("Two clients PATCH the same SLA at the same time with different target sets."),
       "Last-writer-wins; no partial corruption; modifiedTime correct.",
       "PATCH /api/v1/sla/{sla_Id}", "Desk.settings.UPDATE"),

    TC("Edge", "Department deletion with SLAs attached",
       "Negative", "L", "P1", PRE_ADMIN_API,
       steps("Try to delete a department containing 3 SLAs."),
       "Either: cascade delete cleanly, or 409/422 IN_USE with explicit error. Document.",
       "", "Desk.settings.DELETE"),

    TC("Edge", "Migration: import SLAs via Data Administration",
       "Positive", "L", "P2",
       "Admin profile, Data Administration -> Import.",
       steps("Export SLAs from Sandbox; import into prod dept."),
       "Round-trip preserves criteria, escalations, recipients, BH bindings.",
       "", ""),

    TC("Edge", "Localization - non-ASCII SLA names",
       "Positive", "S", "P2", PRE_ADMIN_API,
       steps("POST with name='プレミアムサポート 黄金' (mixed CJK)."),
       "Created OK; UTF-8 round-trips through GET; UI displays correctly.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("Edge", "Recipient list >totalRecepientsCount expectation",
       "Boundary", "M", "P2", PRE_ADMIN_API,
       steps("Recipients summing to 100+ across roles+teams+agentIds."),
       "Server computes totalRecepientsCount accurately; notifications fan out without hitting an undocumented cap.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("Edge", "Time skew between client and server",
       "Negative", "S", "P3", PRE_ADMIN_API,
       steps("Set client clock 10 min ahead; create ticket; observe due times."),
       "Due times are server-anchored (createdTime is server time), not client time.",
       "", ""),

    TC("Edge", "Backwards-compatibility: old payloads without optional fields",
       "Positive", "S", "P2", PRE_ADMIN_API,
       steps("POST without isResponseDueInOnlyForFirstResponse, without calculateDueDateFromTicketCreatedTime."),
       "Defaults applied (false); created OK.",
       "POST /api/v1/sla", "Desk.settings.CREATE"),

    TC("Edge", "Audit Log - delete then recreate same name",
       "Positive", "S", "P2", PRE_ADMIN_API,
       steps("Create -> Delete -> Create with same name."),
       "Both create and delete events present in Audit Log; new SLA has new id.",
       "", ""),
]


# ---- Build outputs ---------------------------------------------------------

def assign_ids(cases: Iterable[TC]) -> list[dict]:
    out = []
    for i, c in enumerate(cases, start=1):
        d = asdict(c)
        d_with_id = {
            "ID": f"TC-SLA-{i:03d}",
            "Module": d["module"],
            "Capability": d["capability"],
            "Category": d["category"],
            "Size": d["size"],
            "Priority": d["priority"],
            "Preconditions": d["preconditions"],
            "Steps": d["steps"],
            "Expected Result": d["expected"],
            "API Endpoint": d["endpoint"],
            "OAuth Scope": d["scope"],
            "Document Ref": d["doc_ref"],
            "Status": d["status"],
            "Notes": d["notes"],
        }
        out.append(d_with_id)
    return out


def write_csv(rows: list[dict], path: pathlib.Path) -> None:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=HEADERS, quoting=csv.QUOTE_ALL)
    w.writeheader()
    for r in rows:
        w.writerow(r)
    path.write_bytes(b"\xef\xbb\xbf" + buf.getvalue().encode("utf-8"))


def write_xlsx(rows: list[dict], path: pathlib.Path) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
    from openpyxl.utils import get_column_letter

    wb = Workbook()

    ws = wb.active
    ws.title = "Test Cases"

    header_fill = PatternFill("solid", fgColor="1F4E79")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10)
    wrap = Alignment(wrap_text=True, vertical="top")
    thin = Side(border_style="thin", color="BFBFBF")
    border = Border(top=thin, left=thin, right=thin, bottom=thin)

    cat_fill = {
        "Positive": PatternFill("solid", fgColor="E2EFDA"),
        "Negative": PatternFill("solid", fgColor="FCE4D6"),
        "Boundary": PatternFill("solid", fgColor="FFF2CC"),
    }
    pri_fill = {
        "P0": PatternFill("solid", fgColor="F8CBAD"),
        "P1": PatternFill("solid", fgColor="FFE699"),
        "P2": PatternFill("solid", fgColor="DDEBF7"),
        "P3": PatternFill("solid", fgColor="EDEDED"),
    }

    ws.append(HEADERS)
    for col_idx, _ in enumerate(HEADERS, start=1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = border

    for r in rows:
        ws.append([r[h] for h in HEADERS])

    last_row = ws.max_row
    for row_idx in range(2, last_row + 1):
        for col_idx, h in enumerate(HEADERS, start=1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.font = body_font
            cell.alignment = wrap
            cell.border = border
        cat_val = ws.cell(row=row_idx, column=HEADERS.index("Category") + 1).value
        if cat_val in cat_fill:
            ws.cell(row=row_idx, column=HEADERS.index("Category") + 1).fill = cat_fill[cat_val]
        pri_val = ws.cell(row=row_idx, column=HEADERS.index("Priority") + 1).value
        if pri_val in pri_fill:
            ws.cell(row=row_idx, column=HEADERS.index("Priority") + 1).fill = pri_fill[pri_val]

    widths = {
        "ID": 12, "Module": 18, "Capability": 36, "Category": 11, "Size": 6,
        "Priority": 9, "Preconditions": 36, "Steps": 60, "Expected Result": 60,
        "API Endpoint": 38, "OAuth Scope": 22, "Document Ref": 22, "Status": 12,
        "Notes": 28,
    }
    for col_idx, h in enumerate(HEADERS, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = widths.get(h, 18)

    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions

    cov = wb.create_sheet("Coverage")
    cov.append(["Dimension", "Value", "Count"])
    for c in cov[1]:
        c.fill = header_fill
        c.font = header_font
        c.alignment = Alignment(horizontal="center")
        c.border = border

    def tally(field: str) -> dict:
        out: dict = {}
        for r in rows:
            v = r[field] or "(blank)"
            out[v] = out.get(v, 0) + 1
        return dict(sorted(out.items(), key=lambda kv: -kv[1]))

    for dim, vals in [
        ("Module", tally("Module")),
        ("Category", tally("Category")),
        ("Priority", tally("Priority")),
        ("Size", tally("Size")),
    ]:
        for v, n in vals.items():
            cov.append([dim, v, n])
        cov.append(["", "", ""])

    cov.append(["Total cases", "", len(rows)])
    cov.column_dimensions["A"].width = 16
    cov.column_dimensions["B"].width = 28
    cov.column_dimensions["C"].width = 10

    leg = wb.create_sheet("Legend")
    leg.append(["Column", "Meaning"])
    for c in leg[1]:
        c.fill = header_fill
        c.font = header_font
        c.alignment = Alignment(horizontal="center")
        c.border = border

    LEGEND = [
        ("ID", "Stable identifier TC-SLA-NNN."),
        ("Module", "Logical grouping: CRUD-*, Validation, Permission, Profile, Execution-*, Looping, EscalationStatus, Edge."),
        ("Capability", "One-line label of what is tested."),
        ("Category", "Positive (happy path), Negative (must-fail), Boundary (edge values)."),
        ("Size", "S/M/L relative effort; L cases need a fixture environment with timers, BH, etc."),
        ("Priority", "P0 = blocker (release-gating); P1 = major; P2 = nice-to-have; P3 = trivial."),
        ("Preconditions", "Environment / authorization / data assumed already in place."),
        ("Steps", "Numbered actions. Run in order."),
        ("Expected Result", "The pass criterion. If actual differs, log a defect and link in Notes."),
        ("API Endpoint", "Method + path under test (where the case is API-driven)."),
        ("OAuth Scope", "Scope required for the call (per docs/zohodesk/features/06a-sla-api-spec.md)."),
        ("Document Ref", "Source of truth: 06a-sla-api-spec.md (API contract) or 06-sla.md (feature behaviour)."),
        ("Status", "Filled by the tester: Verified / Pass / Fail / Blocked."),
        ("Notes", "Free-form: defect ID, deviation from doc, environment quirks."),
    ]
    for row in LEGEND:
        leg.append(list(row))
    leg.column_dimensions["A"].width = 18
    leg.column_dimensions["B"].width = 100
    for r in leg.iter_rows(min_row=2, values_only=False):
        for c in r:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.font = body_font

    wb.save(path)


def main() -> int:
    rows = assign_ids(CASES)
    write_csv(rows, OUT_DIR / "sla.csv")
    write_xlsx(rows, OUT_DIR / "sla.xlsx")
    print(f"Wrote {len(rows)} test cases:")
    print(f"  {OUT_DIR / 'sla.csv'}")
    print(f"  {OUT_DIR / 'sla.xlsx'}")

    counts: dict[str, int] = {}
    for r in rows:
        counts[r["Module"]] = counts.get(r["Module"], 0) + 1
    print("\nBy module:")
    for k, v in sorted(counts.items()):
        print(f"  {k:28s} {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
