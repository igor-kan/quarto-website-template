#!/usr/bin/env python3
"""Unit and integration tests for Quarto Studio template scripts."""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import audit_site  # noqa: E402
import init_site  # noqa: E402
import new_post  # noqa: E402


class TestNewPost(unittest.TestCase):
    def test_slugify(self) -> None:
        self.assertEqual(new_post.slugify("Hello, World! 2026"), "hello-world-2026")
        with self.assertRaises(ValueError):
            new_post.slugify("!!!")

    def test_yaml_escape(self) -> None:
        self.assertEqual(new_post.yaml_escape('A "quoted" \\ path'), 'A \\"quoted\\" \\\\ path')

    def test_create_draft_and_prevent_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            orig_root = new_post.ROOT
            orig_posts = new_post.POSTS_DIR
            try:
                tmp_path = Path(tmp)
                (tmp_path / "posts").mkdir()
                new_post.ROOT = tmp_path
                new_post.POSTS_DIR = tmp_path / "posts"

                # Simulate CLI invocation
                old_argv = sys.argv
                try:
                    sys.argv = [
                        "new_post.py",
                        'Spectral "Methods"',
                        "--categories",
                        "Physics, HPC",
                        "--draft",
                    ]
                    new_post.main()
                    created = tmp_path / "posts" / "spectral-methods" / "index.qmd"
                    self.assertTrue(created.is_file())
                    content = created.read_text(encoding="utf-8")
                    self.assertIn("draft: true", content)
                    self.assertIn('title: "Spectral \\"Methods\\""', content)
                    self.assertIn("categories: [Physics, HPC]", content)

                    # Second call without --force must fail
                    with self.assertRaises(SystemExit):
                        new_post.main()
                finally:
                    sys.argv = old_argv
            finally:
                new_post.ROOT = orig_root
                new_post.POSTS_DIR = orig_posts


class TestInitSitePresets(unittest.TestCase):
    def _copy_template(self, dest: Path) -> Path:
        shutil.copytree(
            ROOT,
            dest,
            ignore=shutil.ignore_patterns("_site", ".quarto", ".git", "__pycache__"),
        )
        return dest

    def test_course_preset(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            site = self._copy_template(Path(tmp) / "course")
            init_site.main([
                "--root", str(site),
                "--title", "PHYD57: Computational Physics",
                "--subtitle", "HPC, C/Fortran, OpenMP, and numerical PDEs.",
                "--author", "Igor Kan",
                "--github-user", "igor-kan",
                "--repo", "phyd57-demo",
                "--preset", "course",
                "--clean-demo",
            ])
            quarto_yml = (site / "_quarto.yml").read_text(encoding="utf-8")
            self.assertIn("notes/index.qmd", quarto_yml)
            self.assertIn("problems/index.qmd", quarto_yml)
            self.assertIn("reference/index.qmd", quarto_yml)
            self.assertEqual(quarto_yml.count("text: Home"), 1)
            self.assertNotIn("text: Posts", quarto_yml)
            self.assertTrue((site / "notes" / "index.qmd").is_file())
            self.assertTrue((site / "problems" / "index.qmd").is_file())
            self.assertTrue((site / "reference" / "index.qmd").is_file())
            self.assertFalse((site / "posts" / "welcome-to-the-template").exists())

    def test_docs_preset(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            site = self._copy_template(Path(tmp) / "docs")
            init_site.main([
                "--root", str(site),
                "--title", "Engine Docs",
                "--repo", "engine-docs",
                "--preset", "docs",
            ])
            quarto_yml = (site / "_quarto.yml").read_text(encoding="utf-8")
            self.assertIn("Documentation", quarto_yml)
            index_qmd = (site / "index.qmd").read_text(encoding="utf-8")
            self.assertIn("[Documentation]{.hero-eyebrow}", index_qmd)

    def test_invalid_repo_slug_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            site = self._copy_template(Path(tmp) / "bad")
            with self.assertRaises(SystemExit):
                init_site.main([
                    "--root", str(site),
                    "--title", "Bad Repo",
                    "--repo", "bad/repo name",
                ])


class TestAuditSite(unittest.TestCase):
    def test_audit_passes_valid_site_and_catches_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            site_dir = Path(tmp) / "_site"
            (site_dir / "posts").mkdir(parents=True)
            (site_dir / "guides").mkdir(parents=True)

            valid_html = (
                '<!doctype html><html><head>'
                '<title>Page</title>'
                '<meta name="color-scheme" content="light dark">'
                '</head><body><h1>Hello</h1><a href="about.html">About</a></body></html>'
            )
            for rel in ("index.html", "about.html", "404.html", "posts/index.html", "guides/index.html"):
                target = site_dir / rel
                target.write_text(valid_html.replace('href="about.html"', 'href="/about.html"'), encoding="utf-8")

            (site_dir / "posts" / "index.xml").write_text(
                '<?xml version="1.0"?><rss version="2.0"><channel><title>Feed</title></channel></rss>',
                encoding="utf-8",
            )
            (site_dir / "sitemap.xml").write_text(
                '<?xml version="1.0"?><urlset><url><loc>https://example.com/</loc></url></urlset>',
                encoding="utf-8",
            )
            (site_dir / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")

            self.assertEqual(audit_site.audit_site(site_dir), [])

            # Inject a broken internal link and missing h1
            (site_dir / "about.html").write_text(
                '<!doctype html><html><head><title>About</title>'
                '<meta name="color-scheme" content="light dark"></head>'
                '<body><a href="missing-page.html">Broken</a></body></html>',
                encoding="utf-8",
            )
            errs = audit_site.audit_site(site_dir)
            self.assertTrue(any("missing <h1>" in e for e in errs))
            self.assertTrue(any("broken internal link" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
