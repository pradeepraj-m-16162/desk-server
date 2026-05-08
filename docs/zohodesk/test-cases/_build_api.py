"""Cross-cutting REST API test-case builder (auth, errors, pagination, webhooks, credits)."""
from __future__ import annotations

import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _common import TC, steps, build  # noqa: E402

DOC = "../features/18-api.md"

PRE = "Org admin user; OAuth client registered; refresh token available."

CASES: list[TC] = []

# Auth ----------------------------------------------------------------------
CASES += [
    TC("Auth-OAuth", "Self Client - generate access token",
       "Positive", "S", "P0", PRE,
       steps("Self-client flow: generate code; exchange for tokens."),
       "200 with access_token, refresh_token, expires_in, scope.", "POST /oauth/v2/token", "", DOC),
    TC("Auth-OAuth", "Web app flow - authorization code",
       "Positive", "M", "P0", PRE,
       steps("Redirect user; receive code; exchange."),
       "200 with tokens.", "POST /oauth/v2/token", "", DOC),
    TC("Auth-OAuth", "Refresh access token",
       "Positive", "S", "P0", PRE,
       steps("POST refresh_token grant."), "200 with new access_token.", "POST /oauth/v2/token", "", DOC),
    TC("Auth-OAuth", "Revoke refresh token",
       "Positive", "S", "P0", PRE,
       steps("POST /oauth/v2/token/revoke."), "200; subsequent refresh fails.",
       "POST /oauth/v2/token/revoke", "", DOC),
    TC("Auth-OAuth", "Authorization with insufficient scopes",
       "Negative", "S", "P0", PRE,
       steps("Request scope=Desk.settings.READ; call POST /api/v1/sla."),
       "401 SCOPE_MISMATCH.", "POST /api/v1/sla", "Desk.settings.READ", DOC),
    TC("Auth-OAuth", "Expired access token",
       "Negative", "S", "P0", PRE,
       steps("Wait > expires_in; call API."), "401 INVALID_OAUTH.", "GET /api/v1/tickets", "Desk.tickets.READ", DOC),
    TC("Auth-OAuth", "Mismatched orgId vs token org",
       "Negative", "S", "P0", PRE,
       steps("Token from Org A; orgId header for Org B."), "401 OAUTH_ORG_MISMATCH.", "GET /api/v1/tickets", "Desk.tickets.READ", DOC),
    TC("Auth-OAuth", "Missing orgId header",
       "Negative", "S", "P0", PRE,
       steps("GET /api/v1/tickets without orgId."), "400 MANDATORY_HEADER_MISSING.", "GET /api/v1/tickets", "Desk.tickets.READ", DOC),
    TC("Auth-OAuth", "Tampered Bearer token",
       "Negative", "S", "P0", PRE,
       steps("Modify a character of access token."), "401 INVALID_OAUTH.", "GET /api/v1/tickets", "Desk.tickets.READ", DOC),
]

# Errors ----------------------------------------------------------------------
CASES += [
    TC("Errors", "400 Bad Request includes errorCode",
       "Negative", "S", "P0", PRE,
       steps("POST malformed body."),
       "400 with body containing errorCode (e.g. INVALID_DATA) and message.", "", "", DOC),
    TC("Errors", "401 INVALID_OAUTH on missing Authorization header",
       "Negative", "S", "P0", PRE,
       steps("GET tickets without Authorization."), "401 INVALID_OAUTH.", "", "", DOC),
    TC("Errors", "403 on cross-tenant access",
       "Negative", "S", "P0", PRE,
       steps("Auth Org A access resource Org B."), "404 (no leakage) or 403.", "", "", DOC),
    TC("Errors", "404 URL not found",
       "Negative", "S", "P0", PRE,
       steps("GET /api/v1/notARoute."), "404 URL_ROUTING_NOT_EXISTS.", "", "", DOC),
    TC("Errors", "405 Method not allowed",
       "Negative", "S", "P0", PRE,
       steps("DELETE /api/v1/tickets (collection)."), "405.", "", "", DOC),
    TC("Errors", "413 Payload Too Large",
       "Boundary", "S", "P1", PRE,
       steps("POST attachment > 50MB (or documented max)."), "413.", "", "", DOC),
    TC("Errors", "415 Unsupported Media Type",
       "Negative", "S", "P1", PRE,
       steps("POST application/xml when API expects JSON."), "415.", "", "", DOC),
    TC("Errors", "422 Unprocessable Entity",
       "Negative", "S", "P0", PRE,
       steps("POST valid JSON failing semantic validation."), "422 with errorCode.", "", "", DOC),
    TC("Errors", "429 Too Many Requests",
       "Negative", "M", "P0", PRE,
       steps("Burst > rate-limit threshold."), "429 with documented Retry-After-style headers.", "", "", DOC),
    TC("Errors", "5xx server-side errors leak no internals",
       "Negative", "M", "P1", PRE,
       steps("Force a known-flaky endpoint."), "500/503; body has errorCode but no stack traces.", "", "", DOC),
]

# Pagination ----------------------------------------------------------------
CASES += [
    TC("Pagination", "from=1, limit=default works",
       "Positive", "S", "P0", PRE,
       steps("GET /api/v1/tickets."), "200 with default page size.", "GET /api/v1/tickets", "Desk.tickets.READ", DOC),
    TC("Pagination", "Page through 250 records",
       "Positive", "M", "P0", PRE,
       steps("Loop with from=1,51,101,151,201,251 limit=50."),
       "Stable ordering across pages; no skips/duplicates.", "GET /api/v1/tickets", "Desk.tickets.READ", DOC),
    TC("Pagination", "limit boundary 0/1/100/101",
       "Boundary", "S", "P0", PRE,
       steps("limit=0,1,100,101."), "0/101 -> 400; 1/100 OK.", "GET /api/v1/tickets", "Desk.tickets.READ", DOC),
    TC("Pagination", "from boundary",
       "Boundary", "S", "P1", PRE,
       steps("from=0 (invalid?), from=very-large."), "0 -> 400; very-large -> empty list.", "GET /api/v1/tickets", "Desk.tickets.READ", DOC),
    TC("Pagination", "Sort + filter combined with paging",
       "Positive", "M", "P1", PRE,
       steps("sortBy=createdTime + filter + paging."),
       "Order is stable across pages.", "GET /api/v1/tickets", "Desk.tickets.READ", DOC),
]

# Include / Conventions / Compatibility -------------------------------------
CASES += [
    TC("Include", "?include=contacts expands contact details",
       "Positive", "S", "P1", PRE,
       steps("GET /api/v1/tickets?include=contacts."),
       "Response embeds the contact object.", "GET /api/v1/tickets", "Desk.tickets.READ", DOC),
    TC("Include", "Invalid include token",
       "Negative", "S", "P1", PRE,
       steps("?include=foo."), "400 INVALID_DATA.", "", "", DOC),
    TC("Compatibility", "Unknown extra fields in request body ignored",
       "Boundary", "S", "P2", PRE,
       steps("POST with extra unknown property."), "Either ignored or 400 (strict). Document.", "", "", DOC),
    TC("Compatibility", "Trailing slash on path",
       "Boundary", "S", "P2", PRE,
       steps("GET /api/v1/tickets/."), "Either accepted or 404. Document.", "", "", DOC),
    TC("Compatibility", "Case-insensitive headers honored",
       "Positive", "S", "P2", PRE,
       steps("Send 'authorization' lowercase."), "200.", "", "", DOC),
]

# API Credits ---------------------------------------------------------------
CASES += [
    TC("Credits", "Fixed-credit endpoint debits expected count",
       "Positive", "S", "P0", PRE,
       steps("Call known fixed endpoint; check credits dashboard."),
       "Decrement matches documented cost.", "", "", DOC),
    TC("Credits", "Variable-credit endpoint scales with payload",
       "Positive", "M", "P0", PRE,
       steps("Call /tickets bulk-update with 1 vs 50 ids."),
       "Larger payload uses proportionally more credits.", "", "", DOC),
    TC("Credits", "Credit alert notification",
       "Positive", "S", "P1", PRE,
       steps("Configure alert at 80%; consume to threshold."),
       "Alert email/notification fires.", "", "", DOC),
    TC("Credits", "Credit exhaustion - 429 with credit error",
       "Negative", "M", "P0", PRE,
       steps("Drain credits; call API."),
       "429 / 402 with documented credit-exhausted errorCode.", "", "", DOC),
    TC("Credits", "Concurrency limits respected",
       "Negative", "M", "P0", PRE,
       steps("Spawn > documented concurrent calls."),
       "Excess calls return 429 / queued per spec.", "", "", DOC),
]

# Webhook -------------------------------------------------------------------
CASES += [
    TC("Webhook", "Register webhook for ticket events",
       "Positive", "S", "P0", PRE,
       steps("POST webhook config with HTTPS URL + events."),
       "201; first delivery within seconds of triggering event.", "POST /api/v1/webhooks", "Desk.settings.CREATE", DOC),
    TC("Webhook", "Outbound webhook signature header",
       "Positive", "S", "P0", PRE,
       steps("Trigger webhook; inspect headers at receiver."),
       "Signature header present; verifiable against shared secret.", "", "", DOC),
    TC("Webhook", "Receiver returns 5xx - retry with backoff",
       "Negative", "M", "P0", PRE,
       steps("Receiver returns 500; trigger webhook."),
       "Retries with exponential backoff up to documented attempts; logged.", "", "", DOC),
    TC("Webhook", "Receiver returns 4xx - no retry",
       "Negative", "S", "P1", PRE,
       steps("Receiver returns 400; trigger."),
       "No retry; failure logged and surfaced to admin UI.", "", "", DOC),
    TC("Webhook", "Disable webhook stops deliveries",
       "Positive", "S", "P0", PRE,
       steps("PATCH isActive=false; trigger event."), "No delivery attempt.", "", "", DOC),
    TC("Webhook", "URL must be HTTPS",
       "Negative", "S", "P0", PRE,
       steps("POST webhook with http:// URL."), "400.",
       "POST /api/v1/webhooks", "Desk.settings.CREATE", DOC),
]

# Java SDK / OpenAPI / GitHub references -----------------------------------
CASES += [
    TC("OpenAPI", "OpenAPI 3.1.0 spec downloadable",
       "Positive", "S", "P1", PRE,
       steps("Download spec from documented GitHub repo."),
       "Valid OpenAPI 3.1.0 file; lints clean against openapi-cli.", "", "", DOC),
    TC("OpenAPI", "Spec contains every documented endpoint",
       "Positive", "M", "P1", PRE,
       steps("Diff TOC of /DeskAPIDocument vs paths{} in spec."),
       "All endpoints accounted for.", "", "", DOC),
    TC("OpenAPI", "Generated client (Java SDK) round-trips create+get ticket",
       "Positive", "M", "P0", PRE,
       steps("Use Java SDK: addTicket then getTicket."),
       "Round-trip succeeds.", "", "", DOC),
]


def main() -> int:
    out = pathlib.Path(__file__).resolve().parent
    build("API", "API (cross-cutting)", CASES, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
