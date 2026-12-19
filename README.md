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
- **Editorial Components**: Minimalist hero banner, stretched-link navigation cards (`.feature-card` & `.course-card`), Notion-style callouts, Mermaid diagrams with dark-mode contrast, MathJax horizontal scroll protection, `lightbox: true` click-to-zoom images, and a clean `@media print` stylesheet.

### Discovery, Navigation & UX
- **Keyboard-First Search**: Overlay search triggered with `/` or `Ctrl/Cmd + K`.
- **Direct Section Links**: Clicking any heading anchor copies its permalink to the clipboard with a subtle live-region toast.
- **Syndication & Social Previews**: Built-in RSS feed (`posts/index.xml`), Open Graph & Twitter card metadata, SVG favicon, breadcrumbs, back-to-top navigation, and a custom `404.qmd`.

### Developer Experience & CI/CD
- **`scripts/init_site.py`**: Rebrand `_quarto.yml`, `index.qmd`, and `posts/` metadata in one command (with optional `--clean-demo`).
- **`scripts/new_post.py`**: Scaffold dated, slugified articles under `posts/<slug>/index.qmd` with `--categories` and `--draft`.
- **Fast Local Scaling**: `execute.freeze: auto`, `./scripts/precompile.sh`, `./scripts/serve_site.sh` (`http://localhost:4200`), and `Makefile` shortcuts.
- **Smart GitHub Actions**: `.github/workflows/publish.yml` skips heavy Python installs when `requirements.txt` has no active packages, uses pip caching when enabled, and cancels superseded builds automatically; `.github/workflows/ci-check.yml` verifies every Pull Request.

---

## Quick Start

### 1. Create a Repository from This Template

Click **Use this template** on GitHub, or clone directly:

```bash
git clone https://github.com/igor-kan/quarto-website-template.git my-site
cd my-site
```

### 2. Bootstrap Your Site Metadata

```bash
python3 scripts/init_site.py \
  --title "My Technical Blog" \
  --subtitle "Essays on physics, software, and systems." \
  --author "Your Name" \
  --github-user "your-username" \
  --repo "my-site" \
  --clean-demo
```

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
