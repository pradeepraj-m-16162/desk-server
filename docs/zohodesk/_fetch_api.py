"""Extract a clean Markdown view of https://desk.zoho.com/DeskAPIDocument.

The full HTML is ~9 MB and renders the entire API reference on one page.
We grab:
  1. The introductory / conceptual chapters (Auth, OAuth, Errors, etc.)
  2. The complete table of contents (every <h2>/<h3>) so the file remains a
     useful navigable reference.
"""
from __future__ import annotations

import pathlib
import re
import urllib.request

from bs4 import BeautifulSoup
from markdownify import markdownify as md

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124.0.0.0 Safari/537.36"
URL = "https://desk.zoho.com/DeskAPIDocument"
OUT = pathlib.Path(__file__).resolve().parent / "features" / "18-api.md"
RAW = pathlib.Path(__file__).resolve().parent / "raw_html" / "18-api.html"


def fetch() -> str:
    req = urllib.request.Request(URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read().decode("utf-8", errors="replace")


CONCEPTUAL_SECTION_IDS = {
    "introduction",
    "getting-started",
    "http-methods",
    "errors",
    "pagination",
    "include",
    "conventions",
    "compatibility",
    "api-credits",
    "credit-allocation-by-edition",
    "concurrency-limits",
    "credit-consumption-model",
    "ratelimit-response-headers",
    "setting-credit-alert-notifications",
    "authenticationoauth",
    "step-1-register-your-application",
    "step2-making-the-authorization-request",
    "generating-oauth-tokens-using-self-client",
    "step-3-generating-tokens",
    "step-4-refreshing-your-access-tokens",
    "step-5-revoking-tokens",
    "using-oauth-token-in-api-calls",
    "oauth-scopes",
    "organization-binding",
    "webhook",
}


def slugify(text: str) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", "-", text).strip("-").lower()
    return s


def main() -> None:
    html = fetch()
    RAW.write_text(html, encoding="utf-8")
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript", "svg"]):
        tag.decompose()

    # Build TOC
    toc_lines: list[str] = []
    for h in soup.find_all(["h1", "h2", "h3"]):
        txt = h.get_text(" ", strip=True)
        if not txt:
            continue
        lvl = int(h.name[1])
        toc_lines.append("  " * (lvl - 1) + f"- {txt}")

    # Extract conceptual chapter content (until the next <h2>)
    chapters_md: list[str] = []
    for h2 in soup.find_all(["h1", "h2"]):
        title = h2.get_text(" ", strip=True)
        slug = slugify(title)
        if slug not in CONCEPTUAL_SECTION_IDS:
            continue
        chunks: list[str] = [str(h2)]
        for sib in h2.next_siblings:
            if getattr(sib, "name", None) in {"h1", "h2"}:
                break
            chunks.append(str(sib))
        chapters_md.append(md("".join(chunks), heading_style="ATX", strip=["a"]).strip())

    body = (
        "# Zoho Desk REST API\n\n"
        f"- Source: <{URL}>\n"
        "- Captured: 2026-05-08\n"
        "- License/Trademarks: All API names, paths, and descriptions are property of Zoho Corporation.\n\n"
        "## Conceptual chapters (Authentication, errors, pagination, webhooks, ...)\n\n"
        + "\n\n---\n\n".join(chapters_md)
        + "\n\n## Complete table of contents\n\n"
        + "Every named section in the official Zoho Desk API reference. Open\n"
        "the source URL above and Ctrl-F the heading to jump to the matching\n"
        "request/response details.\n\n"
        + "\n".join(toc_lines)
        + "\n"
    )
    body = re.sub(r"^\s*no i18n\s*$", "", body, flags=re.MULTILINE)
    body = re.sub(r"\n{3,}", "\n\n", body)
    OUT.write_text(body, encoding="utf-8")
    size = OUT.stat().st_size
    print(f"wrote {OUT} ({size} bytes; {len(toc_lines)} TOC entries)")


if __name__ == "__main__":
    main()
