"""Skills (Skill Types / Skills / Configuration / Mapping) builder."""
from __future__ import annotations

import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _common import TC, steps, build  # noqa: E402

DOC = "../features/10-skills.md"
DOC_API = "../features/18-api.md"

PRE_ADMIN = "Admin token; orgId; dept; agents A1,A2,A3."

CASES: list[TC] = []

# Skill Types
CASES += [
    TC("CRUD-SkillType", "Create skill type 'Language'",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("POST /api/v1/skillTypes name='Language'."),
       "201.", "POST /api/v1/skillTypes", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-SkillType", "Duplicate skill type name",
       "Negative", "S", "P1", PRE_ADMIN,
       steps("POST duplicate."), "400 DUPLICATE_DATA.",
       "POST /api/v1/skillTypes", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-SkillType", "Get skill type",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("GET /api/v1/skillTypes/{id}."), "200.",
       "GET /api/v1/skillTypes/{id}", "Desk.settings.READ", DOC_API),
    TC("CRUD-SkillType", "Update skill type name",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("PATCH name."), "200.",
       "PATCH /api/v1/skillTypes/{id}", "Desk.settings.UPDATE", DOC_API),
    TC("CRUD-SkillType", "Delete skill type with skills",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("DELETE skill type with child skills."),
       "409 IN_USE OR cascade. Document.",
       "DELETE /api/v1/skillTypes/{id}", "Desk.settings.DELETE", DOC_API),
    TC("CRUD-SkillType", "Delete skill type with no children",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("DELETE empty skill type."), "204.",
       "DELETE /api/v1/skillTypes/{id}", "Desk.settings.DELETE", DOC_API),
    TC("CRUD-SkillType", "List skill types",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("GET /api/v1/skillTypes."), "200.",
       "GET /api/v1/skillTypes", "Desk.settings.READ", DOC_API),
]

# Skills
CASES += [
    TC("CRUD-Skill", "Create skill 'Spanish' under Language",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("POST /api/v1/skills typeId={Language} name='Spanish'."), "201.",
       "POST /api/v1/skills", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Skill", "Duplicate skill name same type",
       "Negative", "S", "P1", PRE_ADMIN,
       steps("POST duplicate."), "400.", "POST /api/v1/skills", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Skill", "Same name across different types",
       "Positive", "S", "P2", PRE_ADMIN,
       steps("'Spanish' under 'Language' and 'Spanish' under 'Region'."), "Both created.",
       "POST /api/v1/skills", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Skill", "Get skill",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("GET /api/v1/skills/{id}."), "200.",
       "GET /api/v1/skills/{id}", "Desk.settings.READ", DOC_API),
    TC("CRUD-Skill", "Update skill",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("PATCH name."), "200.",
       "PATCH /api/v1/skills/{id}", "Desk.settings.UPDATE", DOC_API),
    TC("CRUD-Skill", "Delete skill in use by AR",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("AR uses skill 'Spanish'; DELETE skill."),
       "409 IN_USE.", "DELETE /api/v1/skills/{id}", "Desk.settings.DELETE", DOC_API),
    TC("CRUD-Skill", "Delete skill not in use",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("DELETE skill."), "204.",
       "DELETE /api/v1/skills/{id}", "Desk.settings.DELETE", DOC_API),
    TC("CRUD-Skill", "List skills",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("GET /api/v1/skills."), "200.",
       "GET /api/v1/skills", "Desk.settings.READ", DOC_API),
    TC("CRUD-Skill", "Reorder skills in dept",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("POST reorder."), "200.",
       "POST /api/v1/skills/reorder", "Desk.settings.UPDATE", DOC_API),
    TC("CRUD-Skill", "List associated automation rules",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("GET /api/v1/skills/{id}/automationRules."),
       "Returns ARs that reference this skill.",
       "GET /api/v1/skills/{id}/automationRules", "Desk.settings.READ", DOC_API),
]

# Skill Configuration
CASES += [
    TC("Config", "Get skill configuration",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("GET /api/v1/skillConfiguration."),
       "200 with rules.", "GET /api/v1/skillConfiguration", "Desk.settings.READ", DOC_API),
    TC("Config", "Update configuration - subject keyword -> Spanish",
       "Positive", "M", "P0", PRE_ADMIN,
       steps("PATCH config: if subject contains 'hola' -> required skill 'Spanish'."),
       "200; future tickets evaluate against this rule.",
       "PATCH /api/v1/skillConfiguration", "Desk.settings.UPDATE", DOC_API),
    TC("Config", "Get criteria fields available",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("GET available criteria fields for skill in dept."),
       "200 list.", "GET /api/v1/skillConfiguration/criteria", "Desk.settings.READ", DOC_API),
    TC("Config", "Conflicting rules - priority order honored",
       "Boundary", "M", "P1", PRE_ADMIN,
       steps("Two rules both match; priority differs."), "Higher-priority skill assigned first.", "", "", DOC),
]

# Mapping
CASES += [
    TC("Mapping", "Map skill 'Spanish' to A1",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("POST /api/v1/agents/{A1}/skills with [Spanish]."), "200.",
       "POST /api/v1/agents/{id}/skills", "Desk.settings.UPDATE", DOC_API),
    TC("Mapping", "Get skills of agent",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("GET /api/v1/agents/{id}/skills."), "200.",
       "GET /api/v1/agents/{id}/skills", "Desk.settings.READ", DOC_API),
    TC("Mapping", "Map duplicate skill ignored",
       "Boundary", "S", "P2", PRE_ADMIN,
       steps("POST same skill twice."), "Idempotent / 400 duplicate. Document.",
       "POST /api/v1/agents/{id}/skills", "Desk.settings.UPDATE", DOC_API),
    TC("Mapping", "Map skill not in dept",
       "Negative", "S", "P1", PRE_ADMIN,
       steps("POST skill from another dept."), "400.",
       "POST /api/v1/agents/{id}/skills", "Desk.settings.UPDATE", DOC_API),
    TC("Mapping", "Agent skill removed mid-flight - in-flight tickets",
       "Negative", "M", "P1", PRE_ADMIN,
       steps("Ticket assigned via skill match; remove skill from agent."),
       "Ticket retains owner; new tickets re-route.", "", "", DOC),
]

# Execution
CASES += [
    TC("Execution", "Skill-based AR routes to A1 (only Spanish-capable)",
       "Positive", "M", "P0", PRE_ADMIN,
       steps("Configure config rule + AR; create ticket whose subject contains 'hola'."),
       "Ticket assigned to A1.", "POST /api/v1/tickets", "Desk.tickets.CREATE", DOC),
    TC("Execution", "Recalculate skills on ticket update",
       "Positive", "M", "P1", PRE_ADMIN,
       steps("Edit ticket subject to remove 'hola'; call recalculateSkills."),
       "Required-skill set updated; reassignment if config dictates.",
       "POST /api/v1/tickets/{id}/recalculateSkills", "Desk.tickets.UPDATE", DOC_API),
    TC("Execution", "Execute Skill Based Assignment manually",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("POST executeSkillBasedAssignment on a ticket."),
       "Returns assigned agent or 'no match'.",
       "POST /api/v1/tickets/{id}/executeSkillBasedAssignment", "Desk.tickets.UPDATE", DOC_API),
    TC("Execution", "Skill change -> WF listens does NOT fire (TC-004)",
       "Positive", "M", "P1", PRE_ADMIN,
       steps("Mirror TC-004."), "WF does NOT fire.", "", "", DOC),
    TC("Execution", "Reassign by skill -> WF assignment criteria does NOT fire (TC-005)",
       "Positive", "M", "P1", PRE_ADMIN,
       steps("Mirror TC-005."), "WF does NOT fire.", "", "", DOC),
    TC("Execution", "All skill-matched agents offline",
       "Negative", "M", "P0", PRE_ADMIN,
       steps("Mark all skill-matched agents offline; create ticket."),
       "Falls back per Routing Preference.", "", "", DOC),
]

# Permission / Profile / Edge
CASES += [
    TC("Permission", "POST /skills without settings.CREATE",
       "Negative", "S", "P0", "Token READ.",
       steps("POST /skills."), "401/403.",
       "POST /api/v1/skills", "Desk.settings.READ", DOC_API),
    TC("Permission", "PATCH /skillConfiguration without UPDATE",
       "Negative", "S", "P0", "Token READ.",
       steps("PATCH config."), "401/403.",
       "PATCH /api/v1/skillConfiguration", "Desk.settings.READ", DOC_API),
    TC("Permission", "Cross-tenant id",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("Auth Org A; access skill id from Org B."), "404.",
       "GET /api/v1/skills/{id}", "Desk.settings.READ", DOC_API),
    TC("Profile", "Admin UI CRUD on skills",
       "Positive", "S", "P0", "Admin profile.",
       steps("Setup -> General -> Skills; CRUD."), "All ops succeed.", "", "", DOC),
    TC("Profile", "Custom profile w/o 'Manage Skills'",
       "Negative", "S", "P1", "Custom profile.",
       steps("Open Skills setup."), "Read-only.", "", "", DOC),
    TC("Profile", "Agent cannot edit own skills",
       "Negative", "S", "P1", "Agent profile.",
       steps("Try to PATCH own /agents/me/skills."), "403.",
       "POST /api/v1/agents/{id}/skills", "Desk.settings.UPDATE", DOC_API),
    TC("Validation", "Skill name length boundary",
       "Boundary", "S", "P2", PRE_ADMIN,
       steps("Name 100 then 101 chars."), "Per documented max.",
       "POST /api/v1/skills", "Desk.settings.CREATE", DOC_API),
    TC("Edge", "i18n skill names",
       "Positive", "S", "P2", PRE_ADMIN,
       steps("Name='日本語', 'Español'."), "Round-trip OK.",
       "POST /api/v1/skills", "Desk.settings.CREATE", DOC_API),
    TC("Edge", "Bulk map 50 skills to one agent",
       "Boundary", "M", "P2", PRE_ADMIN,
       steps("POST 50 skill ids."), "All persisted or rejected at documented max.",
       "POST /api/v1/agents/{id}/skills", "Desk.settings.UPDATE", DOC_API),
    TC("Edge", "Audit log captures skill mutations",
       "Positive", "S", "P0", "Admin profile.",
       steps("Run CRUD; check audit log."), "All present.", "", "", DOC),
    TC("Edge", "Skill config with 50 rules",
       "Boundary", "M", "P2", PRE_ADMIN,
       steps("PATCH config with 50 rules."),
       "Either accepted or rejected at documented max.",
       "PATCH /api/v1/skillConfiguration", "Desk.settings.UPDATE", DOC_API),
]


def main() -> int:
    out = pathlib.Path(__file__).resolve().parent
    build("SK", "Skills", CASES, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
