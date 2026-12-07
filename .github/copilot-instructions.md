# Copilot Instructions — AI 好物 (`ai-hao-wu`)

AI 好物 is a static Chinese AI tool directory deployed to GitHub Pages at `https://good1uck.github.io/ai-hao-wu/`.

## Build & Asset Commands

- **Install CSS/icon dependencies**: `npm install` (Tailwind CSS v3, `lucide-static`)
- **Full build (HTML + CSS)**: `npm run build`
  - Runs `python scripts/build.py` followed by `tailwindcss -i ./styles/input.css -o ./css/style.css --minify`.
  - Always run `build:html` before `build:css`: Tailwind scans the generated HTML files (`index.html`, `about/`, `category/`, `tool/`, `js/`).
- **Capture tool cover screenshots** (requires Python `playwright` and `Pillow`):
  - All missing covers: `python scripts/capture_covers.py`
  - Specific tools: `python scripts/capture_covers.py <slug1> <slug2>`
  - Force overwrite: `python scripts/capture_covers.py --force <slug>`
- **Local preview**: All internal links and asset paths use the hardcoded prefix `BASE = "/ai-hao-wu"` in `scripts/build.py`. Serve locally with a handler that strips `/ai-hao-wu` (or mount the repo under `/ai-hao-wu/`) so `/ai-hao-wu/css/style.css`, `/ai-hao-wu/js/app.js`, and `/ai-hao-wu/images/tools/*.webp` resolve.

## Architecture

- **Single source of truth**: `data/tools.json` defines `site` metadata, `categories`, and `tools`.
- **Static generation at repo root**: `scripts/build.py` reads `data/tools.json` and `scripts/icons.py` and writes HTML directly to the repository root (`index.html`, `about/index.html`, `category/<slug>/index.html`, `tool/<slug>/index.html`). Note that `build_categories()` and `build_tools()` clean and recreate `category/` and `tool/` on each run.
- **Zero-build GitHub Pages deployment**: `.github/workflows/pages.yml` uploads and deploys `path: .` directly from `main`. Every change to `data/tools.json`, `scripts/build.py`, `scripts/icons.py`, `styles/input.css`, or `js/app.js` **must** be followed by `npm run build` and committing the regenerated HTML and `css/style.css`.
- **Client-side behavior (`js/app.js`)**: Single vanilla JS IIFE with no bundler. Handles:
  - 2-state light/dark theme override (`localStorage["color-scheme"]`, `<meta name="color-scheme">`, `html.dark`, `⌘⇧D` shortcut).
  - Homepage 3-tab quick-browse widget (`精选热门 / 按分类 / 按特性`).
  - Sidebar category expand (`#sidebar-cat-more`), pricing/API/MCP filters (also initialized from URL query params `?pricing=free|freemium|paid`, `?api=1`, `?mcp=1`), and 24-item pagination (`#load-more`).
  - `⌘K` search dialog hydrated from the inline `<script type="application/json" id="cmd-data">` embedded by `scripts/build.py`.

## Key Conventions

- **Never hand-edit generated files**: Do not directly edit `index.html`, `about/index.html`, `category/*/index.html`, `tool/*/index.html`, or `css/style.css`. Edit source files (`data/tools.json`, `scripts/build.py`, `styles/input.css`, `js/app.js`) and run `npm run build`.
- **Tool & category schema (`data/tools.json`)**:
  - `pricing` values must be `"Free"`, `"Freemium"`, `"Paid"`, or `"Contact"` (localized via `PRICE_ZH` in `scripts/build.py`).
  - `added` (`YYYY-MM-DD`) determines reverse-chronological sort order (`TOOLS_SORTED`).
  - Adding a new category requires a matching icon mapping in `CATEGORY_ICONS` (`scripts/build.py`) and corresponding SVG entry in `ICONS` (`scripts/icons.py`, sourced from `node_modules/lucide-static/icons/*.svg`, `16×16`, `stroke-width="1.75"`).
- **Cover images (`images/tools/<slug>.webp`)**:
  - Stored as `800×500` (16:10) WebP. `cover_path()` in `scripts/build.py` renders `<img>` in both directory cards and tool detail browser frames when the file exists, and falls back to the dot-grid monogram preview when absent.
- **Styling & dark mode**:
  - Use the CSS custom properties defined in `styles/input.css` (`--page`, `--surface`, `--hover`, `--subtle`, `--border`, `--border-soft`, `--ink`, `--ink-muted`, `--ink-faint`, `--spark`) rather than hardcoded light-only Tailwind grays so both light and dark modes stay consistent.
  - Keep the inline FOUC-prevention script in `head()` (`scripts/build.py`) in sync with `js/app.js` if changing theme storage keys.
- **Editorial copy**: Keep all tool descriptions original and in Simplified Chinese; preserve the independent, non-affiliated disclaimer in the footer and About page.
