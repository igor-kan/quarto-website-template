# Quarto Studio — Website Template

A refined, Notion-inspired **Quarto website template** designed for technical blogs, essays, research notebooks, and university course hubs. Built for speed, accessibility, light/dark polish, and zero-friction GitHub Pages deployment.

- **Live Demo:** [https://igor-kan.github.io/quarto-website-template](https://igor-kan.github.io/quarto-website-template)
- **Repository:** [https://github.com/igor-kan/quarto-website-template](https://github.com/igor-kan/quarto-website-template)

---

## Highlights & Improvements

### Visual Design & Reading Craft
- **Compiled Light & Dark Sass Themes** (`assets/theme-light.scss`, `assets/theme-dark.scss`) paired with semantic `--qs-*` CSS custom properties (`assets/styles.css`).
- **OS Theme Auto-Detection**: `respect-user-color-scheme: true`, `<meta name="color-scheme" content="light dark">`, and synced native browser scrollbars and controls (`html:has(body.quarto-light/dark)`).
- **Modern CSS Scroll Progress Bar**: Driven natively by `animation-timeline: scroll(root block)` inside `@supports` + `@media (prefers-reduced-motion: no-preference)`, with a minimal passive JS fallback for older browsers.
- **Fluid Accessible Typography**: `clamp()` heading scale (WCAG 1.4.4 zoom-safe), `text-wrap: balance` on headings, `text-wrap: pretty` on body copy, `72ch` prose measure, and `tabular-nums` in tables/dates.
- **Cross-Document View Transitions**: Smooth native MPA page transitions via `@view-transition { navigation: auto; }` with `prefers-reduced-motion` safety and `<link rel="expect" href="#quarto-header" blocking="render">`.
- **Editorial Components & Academic Writing**: Minimalist hero banner, stretched-link navigation cards (`.feature-card` & `.course-card`), Notion-tinted callouts, `<details>` toggles, BibTeX citations (`references.bib`) with hover previews, dark-mode Mermaid diagrams, MathJax overflow protection, `lightbox: true` zoom, and `@media print` CSS.

### Discovery, Navigation & UX
- **Keyboard-First Reader Shortcuts**: `/` or `Ctrl/Cmd + K` (search), `t` (toggle light/dark theme), `g h` / `g p` / `g g` / `g a` (quick navigation), and `?` (accessible `<dialog>` shortcuts sheet).
- **Direct Section Links**: Clicking any heading anchor copies its permalink to the clipboard with a subtle live-region toast.
- **Syndication & Social Previews**: Built-in RSS feed (`posts/index.xml`), custom `1200×630` Open Graph & Twitter preview card (`assets/og-card.png`), geometric SVG favicon, breadcrumbs, back-to-top navigation, and custom `404.qmd`.

### Developer Experience, Presets & QA
- **Multi-Archetype Bootstrapper (`scripts/init_site.py`)**: Choose `--preset blog`, `--preset course` (generates `notes/`, `problems/`, `reference/`, and course roadmap), or `--preset docs` in one command.
- **Post Scaffolder (`scripts/new_post.py`)**: Scaffold dated, slugified articles under `posts/<slug>/index.qmd` with `--categories` and `--draft`.
- **Automated Site Auditor & Test Suite**: `scripts/audit_site.py` checks rendered HTML metadata, broken internal links/images, RSS/sitemap XML, and draft leaks; `tests/test_scripts.py` tests every script and preset (`make check`).
- **Zero-Touch GitHub Actions CI/CD**: `.github/workflows/publish.yml` auto-initializes `gh-pages` on fresh template clones, skips Python setup unless `requirements.txt` has active packages, and deploys in ~25 seconds; `.github/workflows/ci-check.yml` runs `make check` on Pull Requests.

---

## Quick Start

### 1. Clone This Repository

Clone the repository and re-initialize git for your new site:

```bash
git clone https://github.com/igor-kan/quarto-website-template.git my-site
cd my-site
rm -rf .git && git init -b main
```

### 2. Bootstrap Your Site Metadata

```bash
python3 scripts/init_site.py \
  --title "My Technical Blog" \
  --subtitle "Essays on physics, software, and systems." \
  --author "Your Name" \
  --github-user "your-username" \
  --repo "my-site" \
  --preset blog \
  --clean-demo
```

> Use `--preset course` for university course hubs or `--preset docs` for technical documentation sites.

### 3. Write & Preview Locally

```bash
# Scaffold a new draft article
python3 scripts/new_post.py "First Article" --categories "Notes,Setup" --draft

# Live preview
make preview

# Or build & check all outputs
make check
```

### 4. Deploy to GitHub Pages

1. Push to `main`.
2. In your repository's **Settings → Pages**, set **Source** to `Deploy from a branch`, branch `gh-pages`, folder `/ (root)`.
3. GitHub Actions (`Quarto Publish`) renders and publishes the live site automatically.

---

## Repository Layout

```text
.
├── _quarto.yml                    # Core Quarto website, navbar, theme & HTML config
├── index.qmd                      # Minimalist Notion-style homepage
├── about.qmd                      # About & colophon page
├── 404.qmd                        # Custom 404 page
├── Makefile                       # Common dev & verification commands
├── requirements.txt               # Optional Python packages for executable cells
├── assets/
│   ├── favicon.svg                # Crisp SVG favicon
│   ├── harmonic-wave.svg          # Sample vector figure
│   ├── head.html                  # Early <meta name="color-scheme"> anti-FOUC tags
│   ├── enhancements.html          # Scroll fallback, / search shortcut, anchor copy toast
│   ├── theme-light.scss           # Compiled Bootstrap/Quarto light variables
│   ├── theme-dark.scss            # Compiled Bootstrap/Quarto dark variables
│   └── styles.css                 # Elevated Notion design system & print CSS
├── posts/
│   ├── _metadata.yml              # Shared defaults for all posts
│   ├── index.qmd                  # Searchable archive + RSS feed (posts/index.xml)
│   └── <slug>/index.qmd           # Individual articles
├── guides/
│   ├── index.qmd                  # Table-style structured documentation hub
│   └── customization.qmd          # Setup & customization handbook
├── scripts/
│   ├── init_site.py               # One-command template bootstrapper
│   ├── new_post.py                # New post scaffolder
│   ├── precompile.sh              # Freeze-cached full build
│   └── serve_site.sh              # Instant static server on localhost:4200
└── .github/workflows/
    ├── publish.yml                # Automated GitHub Pages deployment
    └── ci-check.yml               # Pull Request render verification
```

---

## License

MIT © 2026 Igor Kan
