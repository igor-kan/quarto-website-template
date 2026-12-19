#!/usr/bin/env python3
"""Bootstrap a new Quarto website from the Quarto Studio template.

Updates site title, subtitle, author, GitHub URLs, footer, and optionally
removes the starter showcase posts so you can start with a clean archive.
"""

from __future__ import annotations

import argparse
import re
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEMO_POSTS = (
    "welcome-to-the-template",
    "math-and-computational-writing",
    "publishing-workflow-guide",
)


def yaml_escape(value: str) -> str:
    """Escape a scalar string for safe double-quoted YAML values."""
    return value.replace("\\", "\\\\").replace('"', '\\"')


def replace_first(text: str, pattern: str, replacement: str) -> str:
    return re.sub(pattern, replacement, text, count=1, flags=re.MULTILINE)


def update_quarto_yml(
    title: str,
    description: str,
    author: str,
    github_user: str,
    repo: str,
    year: int,
) -> None:
    path = ROOT / "_quarto.yml"
    content = path.read_text(encoding="utf-8")

    site_url = f"https://{github_user}.github.io/{repo}"
    repo_url = f"https://github.com/{github_user}/{repo}"
    footer_text = f"© {year} {author}"

    content = replace_first(content, r'^author:\s*".*"$', f'author: "{yaml_escape(author)}"')
    content = replace_first(content, r'^  title:\s*".*"$', f'  title: "{yaml_escape(title)}"')
    content = replace_first(content, r'^  site-url:\s*".*"$', f'  site-url: "{yaml_escape(site_url)}"')
    content = replace_first(content, r'^  repo-url:\s*".*"$', f'  repo-url: "{yaml_escape(repo_url)}"')
    content = replace_first(content, r'^  description:\s*".*"$', f'  description: "{yaml_escape(description)}"')
    content = replace_first(content, r'^    left:\s*".*"$', f'    left: "{yaml_escape(footer_text)}"')
    content = content.replace("https://github.com/igor-kan/quarto-website-template", repo_url)

    path.write_text(content, encoding="utf-8")


def update_index_qmd(title: str, subtitle: str) -> None:
    path = ROOT / "index.qmd"
    content = path.read_text(encoding="utf-8")
    content = replace_first(content, r'^pagetitle:\s*".*"$', f'pagetitle: "{yaml_escape(title)}"')
    content = replace_first(content, r'^# .*$', f"# {title}")
    content = replace_first(content, r'^### .*$', f"### {subtitle}")
    path.write_text(content, encoding="utf-8")


def update_posts_metadata(author: str, title: str, description: str) -> None:
    meta_path = ROOT / "posts" / "_metadata.yml"
    if meta_path.exists():
        meta = meta_path.read_text(encoding="utf-8")
        meta = replace_first(meta, r'^author:\s*".*"$', f'author: "{yaml_escape(author)}"')
        meta_path.write_text(meta, encoding="utf-8")

    posts_index = ROOT / "posts" / "index.qmd"
    if posts_index.exists():
        idx = posts_index.read_text(encoding="utf-8")
        idx = replace_first(idx, r'^    title:\s*".*"$', f'    title: "{yaml_escape(title)} — Posts"')
        idx = replace_first(idx, r'^    description:\s*".*"$', f'    description: "{yaml_escape(description)}"')
        posts_index.write_text(idx, encoding="utf-8")


def clean_demo_posts() -> list[str]:
    removed: list[str] = []
    posts_dir = ROOT / "posts"
    for slug in DEMO_POSTS:
        target = posts_dir / slug
        if target.is_dir():
            shutil.rmtree(target)
            removed.append(slug)
    return removed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Customize this Quarto website template for your own site."
    )
    parser.add_argument("--title", required=True, help="Website title (e.g. 'My Research Notes')")
    parser.add_argument(
        "--subtitle",
        default="Essays, technical notes, and computational writing.",
        help="Short one-line subtitle for the homepage hero and site description",
    )
    parser.add_argument("--author", default="Igor Kan", help="Author name for metadata and footer")
    parser.add_argument("--github-user", default="igor-kan", help="GitHub username or organization")
    parser.add_argument("--repo", required=True, help="GitHub repository slug (e.g. 'my-site')")
    parser.add_argument(
        "--year",
        type=int,
        default=date.today().year,
        help="Copyright year in footer (default: current year)",
    )
    parser.add_argument(
        "--clean-demo",
        action="store_true",
        help="Remove starter showcase posts from posts/",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not re.fullmatch(r"[A-Za-z0-9._-]+", args.github_user):
        raise SystemExit(f"Invalid GitHub user name: {args.github_user}")
    if not re.fullmatch(r"[A-Za-z0-9._-]+", args.repo):
        raise SystemExit(f"Invalid repository slug: {args.repo}")

    update_quarto_yml(
        title=args.title,
        description=args.subtitle,
        author=args.author,
        github_user=args.github_user,
        repo=args.repo,
        year=args.year,
    )
    update_index_qmd(title=args.title, subtitle=args.subtitle)
    update_posts_metadata(author=args.author, title=args.title, description=args.subtitle)

    print(f"Updated _quarto.yml, index.qmd, and posts/ metadata for '{args.title}'.")
    print(f"Site URL: https://{args.github_user}.github.io/{args.repo}")

    if args.clean_demo:
        removed = clean_demo_posts()
        if removed:
            print(f"Removed starter demo posts: {', '.join(removed)}")
        else:
            print("No starter demo posts found to remove.")


if __name__ == "__main__":
    main()
