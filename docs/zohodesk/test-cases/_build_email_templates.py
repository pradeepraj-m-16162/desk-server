"""Email Templates test-case builder."""
from __future__ import annotations

import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _common import TC, steps, build  # noqa: E402

DOC = "../features/11-email-templates.md"
DOC_API = "../features/18-api.md"

PRE_ADMIN = "Admin token; orgId; dept; folder 'Public' exists."

CASES: list[TC] = []

CASES += [
    TC("CRUD-Folder", "Create template folder",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("POST /api/v1/templateFolders name='Tier-1 Replies'."), "201.",
       "POST /api/v1/templateFolders", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Folder", "Update folder name",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("PATCH folder name."), "200.",
       "PATCH /api/v1/templateFolders/{id}", "Desk.settings.UPDATE", DOC_API),
    TC("CRUD-Folder", "Delete folder with templates",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("DELETE folder containing templates."), "409 IN_USE.",
       "DELETE /api/v1/templateFolders/{id}", "Desk.settings.DELETE", DOC_API),
    TC("CRUD-Folder", "Delete empty folder",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("DELETE empty folder."), "204.",
       "DELETE /api/v1/templateFolders/{id}", "Desk.settings.DELETE", DOC_API),
    TC("CRUD-Folder", "List folders",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("GET /api/v1/templateFolders."), "200.",
       "GET /api/v1/templateFolders", "Desk.settings.READ", DOC_API),

    TC("CRUD-Template", "Create template - HTML body",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("POST /api/v1/emailTemplates with subject and HTML body using ${Tickets.subject}."),
       "201; renders correctly on preview.",
       "POST /api/v1/emailTemplates", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Template", "Create template - plain text",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("POST plain-text template."), "Created.",
       "POST /api/v1/emailTemplates", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Template", "Template with attachment",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("POST template + attach file via attachment endpoint."),
       "Attachment cloned with each send; size & type preserved.",
       "POST /api/v1/emailTemplates/{id}/attachments", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Template", "Duplicate template name in folder",
       "Negative", "S", "P1", PRE_ADMIN,
       steps("POST duplicate."), "400 DUPLICATE_DATA.",
       "POST /api/v1/emailTemplates", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Template", "Same name across folders allowed",
       "Positive", "S", "P2", PRE_ADMIN,
       steps("Same name in folder A and B."), "Both succeed.",
       "POST /api/v1/emailTemplates", "Desk.settings.CREATE", DOC_API),
    TC("CRUD-Template", "Get template",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("GET /api/v1/emailTemplates/{id}."), "200.",
       "GET /api/v1/emailTemplates/{id}", "Desk.settings.READ", DOC_API),
    TC("CRUD-Template", "List templates",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("GET /api/v1/emailTemplates."), "200.",
       "GET /api/v1/emailTemplates", "Desk.settings.READ", DOC_API),
    TC("CRUD-Template", "Update template body & subject",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("PATCH body+subject."), "200.",
       "PATCH /api/v1/emailTemplates/{id}", "Desk.settings.UPDATE", DOC_API),
    TC("CRUD-Template", "Move template to another folder",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("PATCH folderId."), "200.",
       "PATCH /api/v1/emailTemplates/{id}", "Desk.settings.UPDATE", DOC_API),
    TC("CRUD-Template", "Delete template in use by Workflow/Macro/SLA",
       "Negative", "M", "P0", PRE_ADMIN,
       steps("Delete template referenced by a WF Send Email action."),
       "Either 409 IN_USE or PATCH cascades; downstream automations log warnings on next fire.",
       "DELETE /api/v1/emailTemplates/{id}", "Desk.settings.DELETE", DOC_API),
    TC("CRUD-Template", "Clone template attachments",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("POST clone-attachments to new template."),
       "Attachments duplicated with same content-type and size.",
       "POST /api/v1/emailTemplates/{id}/cloneAttachments", "Desk.settings.CREATE", DOC_API),
]

# Render
CASES += [
    TC("Render", "Render placeholders against ticket",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("POST /emailTemplates/{id}/render with ticket id."),
       "Resolved subject and body; missing fields render as empty.",
       "POST /api/v1/emailTemplates/{id}/render", "Desk.settings.READ", DOC_API),
    TC("Render", "Fetch placeholders supported",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("GET placeholders endpoint."), "List of supported tokens returned.",
       "GET /api/v1/emailTemplates/placeholders", "Desk.settings.READ", DOC_API),
    TC("Render", "Render with missing/null fields",
       "Positive", "S", "P0", PRE_ADMIN,
       steps("Use ${Tickets.customField} where ticket has it null."),
       "Renders empty (or template's documented default); never raw `${...}`.",
       "POST /api/v1/emailTemplates/{id}/render", "Desk.settings.READ", DOC_API),
    TC("Render", "XSS hardening on user-controlled field",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("Subject contains '<script>alert(1)</script>'; insert into preview."),
       "Rendered escaped; agent UI does not execute script.",
       "POST /api/v1/emailTemplates/{id}/render", "Desk.settings.READ", DOC_API),
]

# Localization & permission & edge
CASES += [
    TC("Localization", "Multiple locale variants",
       "Positive", "M", "P1", PRE_ADMIN,
       steps("Create EN and JA variants under same logical template."),
       "Recipient locale picks correct variant.", "", "", DOC),
    TC("Localization", "Recipient locale unset -> default",
       "Positive", "S", "P1", PRE_ADMIN,
       steps("Send to contact with no locale."), "Default locale variant used.",
       "", "", DOC),
    TC("Permission", "POST without CREATE scope",
       "Negative", "S", "P0", "Token READ.",
       steps("POST emailTemplate."), "401/403.",
       "POST /api/v1/emailTemplates", "Desk.settings.READ", DOC_API),
    TC("Permission", "PATCH without UPDATE scope",
       "Negative", "S", "P0", "Token READ.",
       steps("PATCH."), "401/403.",
       "PATCH /api/v1/emailTemplates/{id}", "Desk.settings.READ", DOC_API),
    TC("Permission", "Light Agent cannot create templates",
       "Negative", "S", "P1", "Light Agent.",
       steps("POST."), "403.",
       "POST /api/v1/emailTemplates", "Desk.settings.CREATE", DOC_API),
    TC("Permission", "Cross-tenant template id",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("Auth Org A access template Org B."), "404.",
       "GET /api/v1/emailTemplates/{id}", "Desk.settings.READ", DOC_API),
    TC("Profile", "Admin UI CRUD",
       "Positive", "S", "P0", "Admin.",
       steps("Setup -> Customization -> Email Templates; CRUD."), "Succeeds.", "", "", DOC),
    TC("Profile", "Folder-level sharing - private template",
       "Positive", "S", "P1", "Admin.",
       steps("Make folder private to Role X; agent in Role Y opens picker."),
       "Templates not visible to Y.", "", "", DOC),
    TC("Validation", "Empty subject",
       "Negative", "S", "P0", PRE_ADMIN,
       steps("POST with subject=''."), "400.",
       "POST /api/v1/emailTemplates", "Desk.settings.CREATE", DOC_API),
    TC("Validation", "Body length boundary",
       "Boundary", "S", "P1", PRE_ADMIN,
       steps("Body 1MB; then 2MB+1."), "Per documented max.",
       "POST /api/v1/emailTemplates", "Desk.settings.CREATE", DOC_API),
    TC("Validation", "Invalid placeholder token",
       "Boundary", "S", "P1", PRE_ADMIN,
       steps("Body uses ${NonExistent.field}."),
       "Created; render shows empty / warning per spec.",
       "POST /api/v1/emailTemplates", "Desk.settings.CREATE", DOC_API),
    TC("Edge", "Bulk-import 100 templates",
       "Boundary", "L", "P2", PRE_ADMIN,
       steps("Import 100 templates via API."), "All created or paginated.",
       "POST /api/v1/emailTemplates", "Desk.settings.CREATE", DOC_API),
    TC("Edge", "Attachment storage quota",
       "Negative", "M", "P1", PRE_ADMIN,
       steps("Add many large attachments approaching org quota."),
       "Either accepted up to limit, or 413/507 with descriptive message.",
       "POST /api/v1/emailTemplates/{id}/attachments", "Desk.settings.CREATE", DOC_API),
    TC("Edge", "Audit log captures template CRUD",
       "Positive", "S", "P0", "Admin.",
       steps("CRUD; check audit log."), "All present.", "", "", DOC),
    TC("Edge", "i18n template name + body",
       "Positive", "S", "P2", PRE_ADMIN,
       steps("Name='初回返信', body in JA."), "Round-trip OK.",
       "POST /api/v1/emailTemplates", "Desk.settings.CREATE", DOC_API),
]


def main() -> int:
    out = pathlib.Path(__file__).resolve().parent
    build("ET", "Email Templates", CASES, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
