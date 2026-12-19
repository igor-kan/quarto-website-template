# Repository Conventions for AI Agents

- **Design System**: Preserve the minimalist Notion-inspired light & dark aesthetic defined in `assets/theme-light.scss`, `assets/theme-dark.scss`, and `assets/styles.css`.
- **Homepage Rule**: Keep `index.qmd` clean and minimal — a hero banner and navigation cards with at most a single short sentence per card.
- **New Articles**: Scaffold posts via `python3 scripts/new_post.py "<Title>" --categories "..."` (add `--draft` for work-in-progress posts).
- **Drafts & Security**: Never commit unredacted credentials, passwords, or private keys to a public repository, even in `draft: true` files.
- **Verification**: Always run `make check` before pushing changes to confirm a clean Quarto render and valid generated outputs (`index.html`, `posts/index.html`, `posts/index.xml`, `guides/index.html`, `about.html`, `404.html`).
