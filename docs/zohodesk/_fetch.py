"""
One-shot fetcher used to seed docs/zohodesk/features/*.md from publicly
accessible Zoho Desk feature/marketing pages.

The Zoho help-portal KB pages (help.zoho.com/portal/en/kb/desk/...) are a
single-page React app whose body is rendered client-side, so they can't be
scraped without a headless browser. The marketing/feature pages on
zoho.com/desk/*.html are server-rendered and contain the same product
descriptions, so we use those as the canonical source.

Run:
    python3 docs/zohodesk/_fetch.py
"""
from __future__ import annotations

import re
import sys
import time
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup
from markdownify import markdownify as md

UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "raw_html"
OUT = ROOT / "features"
RAW.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

# (slug, url, friendly title, canonical help-portal URL for reference)
PAGES: list[tuple[str, str, str, str | None]] = [
    (
        "01-automation-overview",
        "https://www.zoho.com/desk/automation.html",
        "Automation overview",
        "https://help.zoho.com/portal/en/kb/desk/automation",
    ),
    (
        "02-assignment-rules",
        "https://www.zoho.com/desk/ticket-assignment.html",
        "Assignment Rules",
        "https://help.zoho.com/portal/en/kb/desk/automation/assignment-rules",
    ),
    (
        "03-workflows",
        "https://www.zoho.com/desk/workflows.html",
        "Workflows",
        "https://help.zoho.com/portal/en/kb/desk/automation/workflows",
    ),
    (
        "04-blueprint",
        "https://www.zoho.com/desk/blueprint.html",
        "Blueprint",
        "https://help.zoho.com/portal/en/kb/desk/automation/blueprints",
    ),
    (
        "08-support-plans",
        "https://www.zoho.com/desk/support-plans.html",
        "Support Plans",
        "https://help.zoho.com/portal/en/kb/desk/contracts-and-support-plans",
    ),
    (
        "16-features-index",
        "https://www.zoho.com/desk/features.html",
        "Zoho Desk feature index",
        None,
    ),
    (
        "17-agent-productivity",
        "https://www.zoho.com/desk/agent-productivity.html",
        "Agent productivity (Macros, Snippets, Templates)",
        None,
    ),
]


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="replace")


def clean(html: str) -> str:
    """Extract the main editorial content and strip nav/footer/script noise."""
    soup = BeautifulSoup(html, "lxml")

    # Drop obvious non-content
    for sel in [
        "script",
        "style",
        "noscript",
        "iframe",
        "svg",
        "header",
        "footer",
        "nav",
        ".zd-cookie",
        "#zd-header",
        "#zd-footer",
    ]:
        for n in soup.select(sel):
            n.decompose()

    # Best-effort: pick the largest <main>/<section>/<article>/<body>
    candidates = (
        soup.select("main")
        or soup.select("article")
        or soup.select("section")
        or [soup.body or soup]
    )
    candidates.sort(key=lambda n: len(n.get_text(" ", strip=True)), reverse=True)
    main = candidates[0] if candidates else soup

    text = md(str(main), heading_style="ATX", strip=["a"])
    text = re.sub(r"^\s*no i18n\s*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+\n", "\n", text)

    lines = text.splitlines()
    while lines and (lines[0].strip().startswith(("* ", "FEATURES", "AUTOMATE")) or lines[0].strip() == ""):
        lines.pop(0)
    while lines and lines[-1].strip() in {
        "",
        "SIGN UP FOR FREE",
        "SIGN UP NOW",
        "SEE PLANS AND PRICING",
        "Sign up for a free trial",
    }:
        lines.pop()
    return "\n".join(lines).strip()


def page(slug: str, url: str, title: str, help_url: str | None) -> None:
    print(f"-> {slug}: {url}")
    html = fetch(url)
    (RAW / f"{slug}.html").write_text(html, encoding="utf-8")
    body = clean(html)

    front = [f"# {title}", "", f"- Source (server-rendered): <{url}>"]
    if help_url:
        front.append(f"- Reference (help portal, JS-rendered): <{help_url}>")
    front.append(f"- Captured: {time.strftime('%Y-%m-%d')}")
    front.append("")

    (OUT / f"{slug}.md").write_text("\n".join(front) + body + "\n", encoding="utf-8")


def main() -> int:
    for slug, url, title, help_url in PAGES:
        try:
            page(slug, url, title, help_url)
        except Exception as e:
            print(f"FAILED {slug}: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
