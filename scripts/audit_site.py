#!/usr/bin/env python3
"""Static quality auditor for rendered Quarto websites in _site/.

Checks:
  1. Required core outputs exist (index.html, 404.html, RSS, sitemap, robots.txt)
  2. Every HTML page has <title>, <h1>, and <meta name="color-scheme">
  3. Zero broken internal links (<a href>) or missing local images (<img src>)
  4. Valid RSS XML (posts/index.xml) and XML sitemap (sitemap.xml)
  5. Draft (.qmd with `draft: true`) pages are not leaked into _site/
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
REQUIRED_FILES = (
    "index.html",
    "posts/index.html",
    "posts/index.xml",
    "guides/index.html",
    "about.html",
    "404.html",
    "sitemap.xml",
    "robots.txt",
)
SKIP_SCHEMES = ("http", "https", "mailto", "tel", "javascript", "data")


class PageAuditParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_title = False
        self.title_parts: list[str] = []
        self.has_color_scheme = False
        self.h1_count = 0
        self.links: list[str] = []
        self.images: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        t = tag.lower()
        if t == "title":
            self.in_title = True
        elif t == "meta" and attr_map.get("name", "").lower() == "color-scheme":
            if "light" in attr_map.get("content", "") and "dark" in attr_map.get("content", ""):
                self.has_color_scheme = True
        elif t == "h1":
            self.h1_count += 1
        elif t == "a" and "href" in attr_map:
            self.links.append(attr_map["href"])
        elif t == "img" and "src" in attr_map:
            self.images.append(attr_map["src"])

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self.in_title = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)

    @property
    def title(self) -> str:
        return "".join(self.title_parts).strip()


def detect_site_base_path(source_root: Path | None) -> str:
    """Extract optional URL subpath (e.g. '/quarto-website-template') from _quarto.yml site-url."""
    if source_root is None:
        return ""
    quarto_yml = source_root / "_quarto.yml"
    if not quarto_yml.is_file():
        return ""
    text = quarto_yml.read_text(encoding="utf-8", errors="ignore")
    match = re.search(r'^\s*site-url\s*:\s*["\']?([^"\'\n]+)["\']?', text, flags=re.MULTILINE)
    if not match:
        return ""
    path = urlsplit(match.group(1).strip()).path.rstrip("/")
    return path if path.startswith("/") else ""


def resolve_local_target(
    site_dir: Path,
    page_path: Path,
    raw_ref: str,
    site_base_path: str = "",
) -> Path | None:
    ref = raw_ref.strip()
    if not ref or ref.startswith("#"):
        return None
    parsed = urlsplit(ref)
    if parsed.scheme.lower() in SKIP_SCHEMES or parsed.netloc:
        return None

    rel_path = unquote(parsed.path)
    if not rel_path:
        return None

    if rel_path.startswith("/"):
        if site_base_path and (rel_path == site_base_path or rel_path.startswith(site_base_path + "/")):
            rel_path = rel_path[len(site_base_path):] or "/"
        candidate = (site_dir / rel_path.lstrip("/")).resolve()
    else:
        candidate = (page_path.parent / rel_path).resolve()

    if site_dir.resolve() not in (candidate, *candidate.parents):
        return None

    if candidate.is_dir():
        return candidate / "index.html"
    return candidate


def find_draft_qmd_files(source_root: Path) -> list[Path]:
    drafts: list[Path] = []
    for qmd in source_root.rglob("*.qmd"):
        if any(part in {"_site", ".quarto", ".git"} for part in qmd.parts):
            continue
        text = qmd.read_text(encoding="utf-8", errors="ignore")
        match = re.match(r"^---\s*\n(.*?)\n---", text, flags=re.DOTALL)
        if match and re.search(r"^\s*draft\s*:\s*true\s*$", match.group(1), flags=re.MULTILINE):
            drafts.append(qmd)
    return drafts


def audit_site(site_dir: Path, source_root: Path | None = None, strict_required: bool = True) -> list[str]:
    errors: list[str] = []
    site_dir = site_dir.resolve()

    if not site_dir.is_dir():
        return [f"Rendered site directory does not exist: {site_dir}"]

    if strict_required:
        for rel in REQUIRED_FILES:
            if not (site_dir / rel).is_file():
                errors.append(f"Missing required site output: {rel}")

    html_files = sorted(
        p for p in site_dir.rglob("*.html") if "site_libs" not in p.relative_to(site_dir).parts
    )
    if not html_files:
        errors.append("No HTML files found in rendered site.")

    site_base_path = detect_site_base_path(source_root)

    for html_file in html_files:
        rel_page = html_file.relative_to(site_dir)
        parser = PageAuditParser()
        parser.feed(html_file.read_text(encoding="utf-8", errors="replace"))

        if not parser.title:
            errors.append(f"{rel_page}: missing non-empty <title>")
        if not parser.has_color_scheme:
            errors.append(f"{rel_page}: missing <meta name='color-scheme' content='light dark'>")
        if parser.h1_count < 1:
            errors.append(f"{rel_page}: missing <h1> heading")

        for href in parser.links:
            target = resolve_local_target(site_dir, html_file, href, site_base_path)
            if target is not None and not target.exists():
                errors.append(f"{rel_page}: broken internal link '{href}'")

        for src in parser.images:
            target = resolve_local_target(site_dir, html_file, src, site_base_path)
            if target is not None and not target.exists():
                errors.append(f"{rel_page}: missing local image '{src}'")

    # Validate RSS XML if present
    rss_path = site_dir / "posts" / "index.xml"
    if rss_path.is_file():
        try:
            tree = ET.parse(rss_path)
            root_el = tree.getroot()
            if root_el.tag.lower() != "rss" or root_el.find("channel") is None:
                errors.append("posts/index.xml: missing <rss><channel> structure")
        except ET.ParseError as exc:
            errors.append(f"posts/index.xml: invalid XML ({exc})")

    # Validate sitemap XML if present
    sitemap_path = site_dir / "sitemap.xml"
    if sitemap_path.is_file():
        try:
            tree = ET.parse(sitemap_path)
            urls = [el for el in tree.getroot().iter() if el.tag.endswith("url")]
            if not urls:
                errors.append("sitemap.xml: contains zero <url> entries")
        except ET.ParseError as exc:
            errors.append(f"sitemap.xml: invalid XML ({exc})")

    # Verify draft pages are not published into _site/
    if source_root is not None:
        for draft_qmd in find_draft_qmd_files(source_root):
            expected_html = site_dir / draft_qmd.relative_to(source_root).with_suffix(".html")
            if expected_html.is_file() and expected_html.stat().st_size > 256:
                errors.append(f"Draft leaked into _site/: {expected_html.relative_to(site_dir)}")

    return errors


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Audit rendered Quarto site quality and links.")
    parser.add_argument("--site-dir", type=Path, default=ROOT / "_site", help="Path to rendered _site directory")
    parser.add_argument("--source-root", type=Path, default=ROOT, help="Path to Quarto project source root")
    parser.add_argument(
        "--no-strict-required",
        action="store_true",
        help="Do not require default template pages (useful for custom preset layouts)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    errors = audit_site(
        site_dir=args.site_dir,
        source_root=args.source_root,
        strict_required=not args.no_strict_required,
    )
    if errors:
        print(f"Site audit FAILED with {len(errors)} issue(s):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        raise SystemExit(1)

    html_count = len(
        [p for p in args.site_dir.rglob("*.html") if "site_libs" not in p.relative_to(args.site_dir).parts]
    )
    print(f"Site audit PASSED ({html_count} HTML pages, RSS, sitemap, and internal links verified).")


if __name__ == "__main__":
    main()
