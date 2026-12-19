#!/usr/bin/env python3
"""Scaffold a new Quarto post under posts/<slug>/index.qmd."""

from __future__ import annotations

import argparse
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT / "posts"


def slugify(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    if not slug:
        raise ValueError("Title must contain at least one alphanumeric character.")
    return slug


def yaml_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create a new Quarto article in posts/<slug>/index.qmd")
    parser.add_argument("title", help="Post title")
    parser.add_argument("--slug", default="", help="Optional custom URL slug")
    parser.add_argument("--description", "--subtitle", dest="description", default="", help="Short summary")
    parser.add_argument("--categories", default="Notes", help="Comma-separated categories (e.g. 'Math,Python')")
    parser.add_argument("--date", dest="post_date", default=date.today().isoformat(), help="Publish date (YYYY-MM-DD)")
    parser.add_argument("--draft", action="store_true", help="Mark article as draft: true")
    parser.add_argument("--force", action="store_true", help="Overwrite if the post already exists")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    slug = slugify(args.slug or args.title)

    post_dir = (POSTS_DIR / slug).resolve()
    if POSTS_DIR.resolve() not in post_dir.parents:
        raise SystemExit("Refusing to write outside posts/.")

    target = post_dir / "index.qmd"
    if target.exists() and not args.force:
        raise SystemExit(f"Post already exists: {target} (use --force to overwrite)")

    categories = [c.strip() for c in args.categories.split(",") if c.strip()]
    cat_yaml = ", ".join(categories) if categories else "Notes"
    description = args.description or f"Notes on {args.title}."

    lines = [
        "---",
        f'title: "{yaml_escape(args.title)}"',
        f'description: "{yaml_escape(description)}"',
        f'date: "{yaml_escape(args.post_date)}"',
        f"categories: [{cat_yaml}]",
    ]
    if args.draft:
        lines.append("draft: true")
    lines.extend([
        "---",
        "",
        "## Overview",
        "",
        "Write your introduction here.",
        "",
        "## Key Ideas",
        "",
        "- First key point",
        "- Second key point",
        "",
    ])

    post_dir.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines), encoding="utf-8")
    print(f"Created {target.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
