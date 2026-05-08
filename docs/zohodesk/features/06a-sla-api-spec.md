# SLA REST API — internal spec (user-supplied, 2026-05)

> Source: provided by the team alongside the request to author SLA test
> cases. The endpoints below are marked *internal API* in the source. Use
> this file as the canonical contract that
> `docs/zohodesk/test-cases/sla.{xlsx,csv,md}` traces back to.

## Entity attributes (`POST /api/v1/sla` payload, `GET` response)

| Attribute | Type | Required | Notes |
|-----------|------|----------|-------|
| `name` | String | required | Name of the SLA |
| `description` | String | optional | Description |
| `executeOn.triggerFieldInfo.type` | String | required | `ANY` / `ALL` |
| `executeOn.triggerFieldInfo.fieldIds` | long[] | required | Trigger field ids |
| `executeOn.events` | String[] | required | Subset of `CREATE`, `EDIT`, `REPLY` |
| `isActive` | boolean | optional (default true) | Active flag |
| `departmentId` | long | required (Create) | Owning department |
| `executeOnlyWithAccount` | boolean | optional | Only fire on tickets that have an account |
| `calculateDueDateFromTicketCreatedTime` | boolean | optional | Anchor due-date to created time vs. modified time |
| `targets[]` | list | required | One or more SLA targets |

### Target attributes

| Attribute | Type | Required | Notes |
|-----------|------|----------|-------|
| `businessHourId` | long | optional | If null, 24x7 is implied |
| `resolutionDueIn` | int | required | Resolution due-in value |
| `resolutionTimeUnit` | String | required | `MINUTE`, `HOUR`, `DAY` |
| `responseDueIn` | int | optional | Response due-in value |
| `responseTimeUnit` | String | optional | `MINUTE`, `HOUR`, `DAY` |
| `isResponseDueInOnlyForFirstResponse` | boolean | optional | Apply response target only to first reply |
| `isEscalatedOnlyDuringBusinessHours` | boolean | optional | Suppress escalations outside business hours |
| `criteriaDetails.fieldConditions[]` | list | optional | Target-level scoping |
| `criteriaDetails.pattern` | String | optional | Pattern for combining conditions |
| `resolutionEscalations[]` | list | optional | Per-level escalation actions for resolution |
| `responseEscalations[]` | list | optional | Per-level escalation actions for first response |

### Escalation level attributes

| Attribute | Type | Required | Notes |
|-----------|------|----------|-------|
| `level` | String | server-assigned | `1`, `2`, `3`, `4`, ... |
| `whenToEscalate` | String/int | required | Negative = before due (e.g. `-30`), `0` = at due, positive = after due |
| `escalationTimeUnit` | String | required | `MINUTE`, `HOUR`, `DAY` |
| `escalationFieldUpdate.agentId` | long/null | optional | Re-assign owner |
| `escalationFieldUpdate.teamId` | long/null | optional | Re-assign team |
| `escalationFieldUpdate.priority` | String/null | optional | `Low`/`Medium`/`High`/null |
| `agentNotificationTemplateId` | long | optional | Email template for agent |
| `contactNotificationTemplateId` | long/null | optional | Email template for contact |
| `escalationRecepients.agentIds[]` | long[] | optional | |
| `escalationRecepients.lightAgentIds[]` | long[] | optional | |
| `escalationRecepients.roleIds[]` | long[] | optional | |
| `escalationRecepients.roleAndSubOrdinateIds[]` | long[] | optional | |
| `escalationRecepients.teamIds[]` | long[] | optional | |
| `escalationRecepients.otherRecepients[]` | String[] | optional | e.g. `PRIMARY_CONTACT` |
| `escalationRecepients.totalRecepientsCount` | int | server-computed | |

## Endpoints

| Method | Path | Scope | Purpose |
|--------|------|-------|---------|
| GET | `/api/v1/SLAsMetaInfo` | `Desk.settings.READ` | List SLAs meta (id, name, departmentId, isActive). Supports `departmentId`, `status`, `from`, `limit`. |
| GET | `/api/v1/sla` | `Desk.settings.READ` | List SLAs in a department. Required: `departmentId`. Optional: `status`, `from`, `limit` (1-100). |
| POST | `/api/v1/sla` | `Desk.settings.CREATE` | Create an SLA. |
| GET | `/api/v1/sla/{sla_Id}` | `Desk.settings.READ` | Get one SLA. |
| PATCH | `/api/v1/sla/{sla_Id}` | `Desk.settings.UPDATE` | Update an SLA. `targets` replaces all existing targets. |
| DELETE | `/api/v1/sla/{sla_Id}` | `Desk.settings.DELETE` | Delete an SLA. Returns 204. |
| POST | `/api/v1/sla/reorder` | `Desk.settings.UPDATE` | Reorder SLAs in a department. Body: `{departmentId, ids[]}`. |
| POST | `/api/v1/sla/{sla_Id}/targets` | `Desk.settings.CREATE` | Add an SLA target. |
| PATCH | `/api/v1/sla/{sla_Id}/targets/{target_Id}` | `Desk.settings.UPDATE` | Update an SLA target. |
| DELETE | `/api/v1/sla/{sla_Id}/targets/{target_Id}` | `Desk.settings.DELETE` | Delete an SLA target. Returns 204. |
| POST | `/api/v1/sla/escalationStatus` | `Desk.automations.UPDATE` | Update escalation status for a department. Body: `{departmentId, status}`. Status: `ACTIVE` / `INACTIVE`. |
| GET | `/api/v1/sla/escalationStatus` | `Desk.automations.READ` | Get escalation status for a department. |

## Notes used by test cases

- **Target evaluation** — when multiple targets exist on one SLA, the
  matching target is selected by `criteriaDetails`. The first SLA whose
  top-level criteria matches wins; within it, the first target whose
  `criteriaDetails` matches is applied.
- **`whenToEscalate`** — negative = "before due", `0` = "at due",
  positive = "after due". Unit comes from `escalationTimeUnit`.
- **`isEscalatedOnlyDuringBusinessHours`** — when true, escalation
  triggers fire only inside the configured Business Hours window even if
  the wall-clock has crossed the threshold.
- **`executeOn.events`** — controls when the SLA *engine* re-evaluates
  the ticket. Common values: `CREATE`, `EDIT`, `REPLY`.
- **Looping / chaining** — SLA escalation field updates do **not**
  re-trigger Workflow Rules (mirrors TC-033/TC-034 in the team's
  Workflow chaining matrix).
