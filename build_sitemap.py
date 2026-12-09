#!/usr/bin/env python3
"""Regenerate sitemap.xml with lastmod taken from each file's last git commit."""
import subprocess
from xml.sax.saxutils import escape

BASE = "https://manabcodes.github.io/"
FILES = [
    "index.html",
    "CV.pdf",
    "appearances/aiforgood-geneva.html",
    "appearances/china-privacy.html",
    "appearances/awami-league-dead.html",
    "appearances/bnp-heading-where.html",
    "appearances/madrid-me-mata.html",
]

def url(path):
    if path.endswith("index.html"):
        return BASE + path[: -len("index.html")]
    return BASE + path

def lastmod(path):
    out = subprocess.run(
        ["git", "log", "-1", "--format=%cs", "--", path],
        capture_output=True, text=True,
    ).stdout.strip()
    return out or None  # None if the file was never committed

rows = []
for f in FILES:
    d = lastmod(f)
    mod = f"<lastmod>{d}</lastmod>" if d else ""
    rows.append(f"  <url><loc>{escape(url(f))}</loc>{mod}</url>")

xml = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "\n".join(rows)
    + "\n</urlset>\n"
)
open("sitemap.xml", "w", encoding="utf-8").write(xml)
print(f"Wrote sitemap.xml with {len(rows)} URLs")