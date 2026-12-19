#!/usr/bin/env python3
"""Bootstrap a new Quarto website from the Quarto Studio template.

Supports three presets:
  - blog   : Technical blog & essay archive (default)
  - course : University course site (Lecture Notes, Problem Sets, Reference + Roadmap)
  - docs   : Technical documentation & handbook hub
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
    root: Path,
    title: str,
    description: str,
    author: str,
    github_user: str,
    repo: str,
    year: int,
    preset: str,
) -> None:
    path = root / "_quarto.yml"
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

    if preset == "course":
        course_nav = (
            "    left:\n"
            "      - href: index.qmd\n"
            "        text: Home\n"
            "      - href: notes/index.qmd\n"
            "        text: Lecture Notes\n"
            "      - href: problems/index.qmd\n"
            "        text: Problem Sets\n"
            "      - href: reference/index.qmd\n"
            "        text: Reference\n"
        )
        content = re.sub(
            r"    left:\n(?:      .*\n)+",
            course_nav,
            content,
            count=1,
        )
    elif preset == "docs":
        docs_nav = (
            "    left:\n"
            "      - href: index.qmd\n"
            "        text: Home\n"
            "      - href: guides/index.qmd\n"
            "        text: Documentation\n"
            "      - href: posts/index.qmd\n"
            "        text: Changelog\n"
            "      - href: about.qmd\n"
            "        text: About\n"
        )
        content = re.sub(
            r"    left:\n(?:      .*\n)+",
            docs_nav,
            content,
            count=1,
        )

    path.write_text(content, encoding="utf-8")


def apply_preset_pages(root: Path, title: str, subtitle: str, preset: str) -> None:
    index_path = root / "index.qmd"

    if preset == "blog":
        content = index_path.read_text(encoding="utf-8")
        content = replace_first(content, r'^pagetitle:\s*".*"$', f'pagetitle: "{yaml_escape(title)}"')
        content = replace_first(content, r'^# .*$', f"# {title}")
        content = replace_first(content, r'^### .*$', f"### {subtitle}")
        index_path.write_text(content, encoding="utf-8")
        return

    if preset == "course":
        index_path.write_text(
            f'''---
pagetitle: "{yaml_escape(title)}"
page-layout: full
title-block-style: none
toc: false
---

::: {{.hero-banner}}
[Course Hub]{{.hero-eyebrow}}

# {title}
### {subtitle}
:::

::: {{.card-grid}}
::: {{.course-card}}
### [Lecture Notes](notes/index.qmd)
Chapter derivations, annotated slides, and weekly study guides.
:::

::: {{.course-card}}
### [Problem Sets](problems/index.qmd)
Homework assignments, computational labs, and practice questions.
:::

::: {{.course-card}}
### [Reference & Tools](reference/index.qmd)
Formula sheets, environment setup, and numerical toolkits.
:::
:::

## Course Schedule

| Week | Topic | Materials | Notes |
| :--- | :--- | :--- | :--- |
| Week 1 | Foundations & Setup | [Lecture Notes](notes/index.qmd) | Environment & syllabus |
| Week 2 | Core Theory | [Problem Sets](problems/index.qmd) | Assignment 1 released |
| Week 3 | Computational Methods | [Reference](reference/index.qmd) | Benchmark lab |
''',
            encoding="utf-8",
        )

        sections = {
            "notes": ("Lecture Notes", "Weekly lecture write-ups, derivations, and conceptual summaries."),
            "problems": ("Problem Sets", "Assignments, project prompts, and computational exercises."),
            "reference": ("Reference", "Command-line guides, mathematical identities, and tool setup."),
        }
        for folder, (sec_title, sec_desc) in sections.items():
            sec_dir = root / folder
            sec_dir.mkdir(parents=True, exist_ok=True)
            sec_index = sec_dir / "index.qmd"
            if not sec_index.exists():
                sec_index.write_text(
                    f'''---
title: "{yaml_escape(sec_title)}"
subtitle: "{yaml_escape(sec_desc)}"
page-layout: full
toc: false
listing:
  contents: "*.qmd"
  exclude:
    filename: "index.qmd"
  type: table
  sort: "title asc"
  filter-ui: true
  fields: [title, description, date]
---

Add `.qmd` files in `{folder}/` to populate this table automatically.
''',
                    encoding="utf-8",
                )
        return

    if preset == "docs":
        index_path.write_text(
            f'''---
pagetitle: "{yaml_escape(title)}"
page-layout: full
title-block-style: none
toc: false
---

::: {{.hero-banner}}
[Documentation]{{.hero-eyebrow}}

# {title}
### {subtitle}

::: {{.hero-actions}}
[Read Documentation](guides/index.qmd){{.hero-btn .hero-btn-primary}}
[Release Notes](posts/index.qmd){{.hero-btn}}
:::
:::

::: {{.card-grid}}
::: {{.feature-card}}
### [Guides & Reference](guides/index.qmd)
Architecture handbooks, configuration options, and operational playbooks.
:::

::: {{.feature-card}}
### [Changelog & Notes](posts/index.qmd)
Engineering updates, design decisions, and migration notes.
:::

::: {{.feature-card}}
### [About](about.qmd)
Project scope, design principles, and maintenance guidelines.
:::
:::
''',
            encoding="utf-8",
        )


def update_posts_metadata(root: Path, author: str, title: str, description: str) -> None:
    meta_path = root / "posts" / "_metadata.yml"
    if meta_path.exists():
        meta = meta_path.read_text(encoding="utf-8")
        meta = replace_first(meta, r'^author:\s*".*"$', f'author: "{yaml_escape(author)}"')
        meta_path.write_text(meta, encoding="utf-8")

    posts_index = root / "posts" / "index.qmd"
    if posts_index.exists():
        idx = posts_index.read_text(encoding="utf-8")
        idx = replace_first(idx, r'^    title:\s*".*"$', f'    title: "{yaml_escape(title)} — Posts"')
        idx = replace_first(idx, r'^    description:\s*".*"$', f'    description: "{yaml_escape(description)}"')
        posts_index.write_text(idx, encoding="utf-8")


def clean_demo_posts(root: Path) -> list[str]:
    removed: list[str] = []
    posts_dir = root / "posts"
    for slug in DEMO_POSTS:
        target = posts_dir / slug
        if target.is_dir():
            shutil.rmtree(target)
            removed.append(slug)
    return removed


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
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
        "--preset",
        choices=("blog", "course", "docs"),
        default="blog",
        help="Site archetype preset: blog (default), course, or docs",
    )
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
    parser.add_argument(
        "--root",
        type=Path,
        default=ROOT,
        help="Project root directory (defaults to repository root)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    if not re.fullmatch(r"[A-Za-z0-9._-]+", args.github_user):
        raise SystemExit(f"Invalid GitHub user name: {args.github_user}")
    if not re.fullmatch(r"[A-Za-z0-9._-]+", args.repo):
        raise SystemExit(f"Invalid repository slug: {args.repo}")

    root = args.root.resolve()
    update_quarto_yml(
        root=root,
        title=args.title,
        description=args.subtitle,
        author=args.author,
        github_user=args.github_user,
        repo=args.repo,
        year=args.year,
        preset=args.preset,
    )
    apply_preset_pages(root=root, title=args.title, subtitle=args.subtitle, preset=args.preset)
    update_posts_metadata(root=root, author=args.author, title=args.title, description=args.subtitle)

    print(f"Updated site '{args.title}' using preset '{args.preset}'.")
    print(f"Site URL: https://{args.github_user}.github.io/{args.repo}")

    if args.clean_demo:
        removed = clean_demo_posts(root)
        if removed:
            print(f"Removed starter demo posts: {', '.join(removed)}")
        else:
            print("No starter demo posts found to remove.")


if __name__ == "__main__":
    main()
