# SKonstruct.github.io

The public website for the SKonstruct launchers: <https://skonstruct.github.io/>. Plain HTML, CSS and JavaScript, no build step.

## Layout

- `llms.txt` (a short Markdown summary for AI tools, kept to the same rules as the pages), `index.html`, `skapsule/`, `skapsule-nx/`, `skradle/`, `skgfx/`, `code-mods/`, `gethooked/`, `downloads/`, `faq/`, `brand/`, `legal/`, `404.html`: the pages.
- `brand/`: besides its page, the shared brand files the launchers copy from: the icon, the glyph, the colour tokens and the disclaimer line. See [brand/README.md](brand/README.md).
- `assets/`: `site.css` (the whole design system) and `site.js` (copy buttons, GitHub release lookup, tabs, compare slider, nav), `fonts/` (Unbounded, Instrument Sans and DM Mono, self-hosted, SIL OFL, licence in `OFL.txt`), `img/` (game art, launcher captures), `icons/`.
- `scripts/fetch_images.py`: gets the images other repos maintain, which are not kept here: the launchers' screenshots (`docs/images` in SKradle, SKapsule and SKapsule-iOS). SKapsule-NX's (`assets/img/nx-*.webp`) are kept here while its repo is private. Every deploy runs it, and a weekly one picks up changes.
- `scripts/fetch_gethooked.py`: writes `gethooked/api/` (the API reference) and `maven/` (what mod authors build against) from the gethooked releases. Also run by every deploy.
- `DESIGN.md`: tokens, type and motion rules every page follows.
- `scripts/check.py`: the CI check (standard library only): disclaimer on every page, links and anchors, alt text, no third-party loads, no release numbers, one header and footer, `llms.txt` valid.

## Working on it

```
python3 scripts/fetch_images.py   # once, and after an image changed; --local .. takes them from checkouts next to this one
python3 scripts/fetch_gethooked.py # the same for gethooked; --local .. needs its build.sh and package.sh first
python3 -m http.server      # then open http://localhost:8000
python3 scripts/check.py && python3 scripts/check_brand.py
npx prettier@3 --write .    # formats the pages, site.css and site.js
ruff format scripts && ruff check scripts
```

Pages share one header and footer: change it on every page, then run the check. Pushing to `main` runs the check and deploys with GitHub Pages (Settings > Pages > Source: GitHub Actions).

## Rules

Every page carries the disclaimer line from `brand/legal/disclaimer.md`. No release version numbers in the copy (link to Releases); OS minimums are fine. No analytics and nothing loaded from other sites (the Downloads page's GitHub API request is the one call). SKradle is described as a work in progress until it has a release.

## Licence

Code: [PolyForm Noncommercial 1.0.0](LICENSE). Text, images, names and logos: all rights reserved. The files in `brand/` have [their own terms](brand/LICENSE). Fonts and icons keep their own licences. Spiral Knights art and names are © Grey Havens, LLC and used to describe the game the launchers run.
