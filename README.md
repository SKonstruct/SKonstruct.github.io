# SKonstruct.github.io

The public website for the SKonstruct launchers: <https://skonstruct.github.io/>. Plain HTML, CSS and JavaScript, no build step.

## Layout

- `llms.txt` (a short Markdown summary for AI tools, kept to the same rules as the pages), `index.html`, `skapsule/`, `skradle/`, `skgfx/`, `downloads/`, `faq/`, `brand/`, `legal/`, `404.html`: the pages.
- `assets/`: the design kit (only the files these pages load: `system.css`, `motion/`, `layout/`, `moments/`, `diagrams/`, `backgrounds/`, `ui/`, taken from taste-skill, MIT, unedited; licence in `LICENSE-taste-skill`; copy more from the kit when a page needs it), `site.css` and `site.js` (what the kit lacks), `fonts/` (Urbanist and DM Mono, self-hosted, SIL OFL, licence in `OFL.txt`), `img/`, `brand/` (copied from the brand repository at 3980e6e).
- `DESIGN.md`: tokens, type and motion rules every page follows.
- `scripts/check.py`: the CI check (standard library only): disclaimer on every page, links and anchors, alt text, no third-party loads, no release numbers, one header and footer, `llms.txt` valid.

## Working on it

```
python3 -m http.server      # then open http://localhost:8000
python3 scripts/check.py
npx prettier@3 --write .    # formats the pages, site.css and site.js (the kit in assets/ is left alone)
ruff format scripts && ruff check scripts
```

Pages share one header and footer: change it on every page, then run the check. Pushing to `main` runs the check and deploys with GitHub Pages (Settings > Pages > Source: GitHub Actions).

## Rules

Every page carries the disclaimer line from `brand`. No release version numbers in the copy (link to Releases); OS minimums are fine. No analytics and nothing loaded from other sites (the Downloads page's GitHub API request is the one call). SKradle is described as a work in progress until it has a release.

## Licence

[MIT](LICENSE). Spiral Knights art and names are © Grey Havens, LLC and used to describe the game the launchers run.
